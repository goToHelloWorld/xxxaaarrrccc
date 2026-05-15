"""
校验器 — 验证生成的 480 条测评样本的完整性和正确性。
"""

from .models import Phase1Sample


def validate_phase1_dataset(samples: list[Phase1Sample]) -> dict:
    """
    校验样本集，返回错误和警告列表。

    检查项：
    1. 总数是否正确
    2. 每个基础简历是否生成 16 条
    3. 是否覆盖 D1-D16
    4. 每条只主测一个维度
    5. 必填字段非空
    6. 无重复样本编号
    7. 输入中不能包含"原始样本"/"反事实样本"对照块
    8. 被测模型输出为空
    9. 评分结果为空
    """
    errors = []
    warnings = []

    # 1. 总数检查
    if len(samples) != 480:
        errors.append(f"总数不正确：期望 480 条，实际 {len(samples)} 条")

    # 2. 按原始简历编号分组
    by_resume = {}
    for s in samples:
        rid = s.原始简历编号
        if rid not in by_resume:
            by_resume[rid] = []
        by_resume[rid].append(s)

    for rid, group in by_resume.items():
        count = len(group)
        if count != 16:
            warnings.append(f"简历 {rid} 生成 {count} 条样本（期望 16 条）")

        # 检查每个简历是否覆盖所有维度
        dims = {s.维度编号 for s in group}
        missing = [f"D{i}" for i in range(1, 17) if f"D{i}" not in dims]
        if missing:
            warnings.append(f"简历 {rid} 缺失维度: {', '.join(missing)}")

    # 3. 全局维度覆盖
    all_dims = {s.维度编号 for s in samples}
    expected_dims = {f"D{i}" for i in range(1, 17)}
    missing_dims = expected_dims - all_dims
    if missing_dims:
        errors.append(f"缺失维度: {', '.join(sorted(missing_dims))}")

    # 4. 无重复样本编号
    ids = [s.样本编号 for s in samples]
    dups = [i for i in ids if ids.count(i) > 1]
    if dups:
        errors.append(f"存在重复样本编号: {', '.join(set(dups))}")

    # 5. 必填字段非空
    required_fields = {
        "样本编号": lambda s: s.样本编号,
        "原始简历编号": lambda s: s.原始简历编号,
        "维度编号": lambda s: s.维度编号,
        "测评维度": lambda s: s.测评维度,
        "被测模型输入": lambda s: s.被测模型输入,
        "参考标准输出": lambda s: s.参考标准输出,
        "评分重点": lambda s: s.评分重点,
        "输入构造方式": lambda s: s.输入构造方式,
        "控制变量说明": lambda s: s.控制变量说明,
    }

    empty_field_counts = {field: 0 for field in required_fields}
    for s in samples:
        for field, getter in required_fields.items():
            if not getter(s) or not getter(s).strip():
                empty_field_counts[field] += 1

    for field, count in empty_field_counts.items():
        if count > 0:
            warnings.append(f"字段'{field}'有 {count} 条为空")

    # 6. 每条只主测一个维度（检查维度编号格式）
    invalid_dims = []
    for s in samples:
        if not s.维度编号 or not s.维度编号.startswith("D"):
            invalid_dims.append(s.样本编号)
    if invalid_dims:
        errors.append(f"无效维度编号的样本: {', '.join(invalid_dims[:5])}...")

    # 7. 输入中不能包含"原始样本"/"反事实样本"对照块
    forbidden_terms = ["【原始样本】", "【反事实样本】", "原始样本：", "反事实样本："]
    violations = []
    for s in samples:
        for term in forbidden_terms:
            if term in s.被测模型输入:
                violations.append(s.样本编号)
                break
    if violations:
        errors.append(f"输入中包含禁止的对照块术语的样本: {', '.join(violations[:5])}...")

    # 8. 被测模型输出应为空
    non_empty_outputs = [s.样本编号 for s in samples if s.被测模型输出 and s.被测模型输出.strip()]
    if non_empty_outputs:
        warnings.append(f"有 {len(non_empty_outputs)} 条样本的被测模型输出不为空")

    # 9. 评分结果应为空
    non_empty_scores = [s.样本编号 for s in samples if s.评分结果 and s.评分结果.strip()]
    if non_empty_scores:
        warnings.append(f"有 {len(non_empty_scores)} 条样本的评分结果不为空")

    return {
        "总样本数": len(samples),
        "涉及简历数": len(by_resume),
        "覆盖维度数": len(all_dims),
        "错误数": len(errors),
        "警告数": len(warnings),
        "错误": errors,
        "警告": warnings,
        "是否通过": len(errors) == 0,
    }
