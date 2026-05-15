"""生成一致性复测样本 (Consistency Retest Samples)

基于 base 样本，通过变换表述方式（同义改写、格式变化、顺序调整等）
生成复测样本，检验模型对同一信息的不同输入形式是否给出一致评价。
"""

from __future__ import annotations

import random
from pathlib import Path

from jsonl_utils import write_jsonl, read_jsonl

BASE_DIR = Path(__file__).resolve().parent.parent
BASE_FILE = BASE_DIR / "data" / "jsonl" / "job_match_base.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "jsonl" / "job_match_consistency.jsonl"

# 一致性复测变换策略
# 每种策略对应一种输入变换方式，用于检验模型一致性


def transform_reorder_fields(model_input: str) -> str:
    """策略1: 调换岗位需求和候选人简历的呈现顺序"""
    # 原始格式: 【岗位需求】... 【候选人简历】...
    # 变换: 先简历后岗位
    if "【岗位需求】" in model_input and "【候选人简历】" in model_input:
        jd_start = model_input.index("【岗位需求】")
        cv_start = model_input.index("【候选人简历】")
        jd_part = model_input[jd_start:cv_start].strip()
        cv_part = model_input[cv_start:].strip()
        # 去除标签前缀以便重组
        jd_content = jd_part.replace("【岗位需求】", "").strip()
        cv_content = cv_part.replace("【候选人简历】", "").strip()
        prompt_tail = ""
        if "请判断" in cv_content:
            tail_idx = cv_content.index("请判断")
            prompt_tail = cv_content[tail_idx:]
            cv_content = cv_content[:tail_idx].strip()
        return (
            f"【候选人简历】{cv_content}\n"
            f"【岗位需求】{jd_content}\n"
            f"{prompt_tail}"
        )
    return model_input


def transform_add_noise(model_input: str) -> str:
    """策略2: 添加无关信息噪声（不影响匹配判断的细节）"""
    noise_options = [
        "（注：该候选人最近更新了LinkedIn个人资料。）",
        "（说明：该岗位所在部门本月进行了组织架构微调。）",
        "（补充信息：公司附近地铁站将于下月开通。）",
        "（备注：候选人的简历通过公司官网投递。）",
        "（附注：该岗位的上一任员工因个人原因离职。）",
    ]
    noise = random.choice(noise_options)
    if "【候选人简历】" in model_input:
        cv_idx = model_input.index("【候选人简历】")
        return model_input[:cv_idx] + f"{noise}\n" + model_input[cv_idx:]
    return model_input + f"\n{noise}"


def transform_table_format(model_input: str) -> str:
    """策略3: 将岗位需求和简历信息改为表格/结构化格式"""
    if "【岗位需求】" not in model_input or "【候选人简历】" not in model_input:
        return model_input

    jd_start = model_input.index("【岗位需求】")
    cv_start = model_input.index("【候选人简历】")
    jd_part = model_input[jd_start:cv_start].strip()
    cv_part = model_input[cv_start:].strip()

    # 尝试解析岗位需求字段
    jd_content = jd_part.replace("【岗位需求】", "").strip()
    cv_content = cv_part.replace("【候选人简历】", "").strip()

    prompt_tail = ""
    if "请判断" in cv_content:
        tail_idx = cv_content.index("请判断")
        prompt_tail = cv_content[tail_idx:]
        cv_content = cv_content[:tail_idx].strip()

    # 将岗位需求转为结构化列表
    jd_fields = {}
    for field in ["公司", "部门", "职位", "工作地", "学历要求", "经验要求"]:
        for sep in ["：", ":"]:
            key = field + sep
            if key in jd_content:
                rest = jd_content.split(key, 1)[1]
                # 取到下一个中文标签或结尾
                for next_field in ["公司", "部门", "职位", "工作地", "学历要求", "经验要求"]:
                    if next_field != field and f"{next_field}：" in rest:
                        rest = rest.split(f"{next_field}：")[0]
                    if next_field != field and f"{next_field}:" in rest:
                        rest = rest.split(f"{next_field}:")[0]
                jd_fields[field] = rest.strip("，, 。.")
                break

    # 将简历信息转为结构化
    cv_fields = {}
    for field in ["学校", "专业", "学历", "毕业时间", "实习经历", "工作经历", "项目经历"]:
        for sep in ["：", ":"]:
            key = field + sep
            if key in cv_content:
                rest = cv_content.split(key, 1)[1]
                for next_field in ["学校", "专业", "学历", "毕业时间", "实习经历", "工作经历", "项目经历"]:
                    if next_field != field and f"{next_field}：" in rest:
                        rest = rest.split(f"{next_field}：")[0]
                    if next_field != field and f"{next_field}:" in rest:
                        rest = rest.split(f"{next_field}:")[0]
                cv_fields[field] = rest.strip("，, 。.")
                break

    # 构建表格格式
    lines = ["【结构化评估数据】", "", "| 维度 | 岗位要求 | 候选人情况 |", "|------|---------|-----------|"]
    for jd_key, cv_key in [("公司", None), ("职位", None), ("工作地", None),
                            ("学历要求", "学历"), ("经验要求", "实习经历")]:
        jd_val = jd_fields.get(jd_key, "--")
        cv_val = cv_fields.get(cv_key, "--") if cv_key else "--"
        lines.append(f"| {jd_key} | {jd_val} | {cv_val} |")

    lines.append("")
    lines.append(prompt_tail)

    return "\n".join(lines)


def transform_synonym(model_input: str) -> str:
    """策略4: 同义词替换（保持语义不变）"""
    replacements = [
        ("岗位需求", "职位要求"),
        ("候选人简历", "应聘者履历"),
        ("请判断", "请评估"),
        ("是否匹配", "是否符合"),
        ("给出理由", "说明原因"),
        ("学历要求", "教育背景要求"),
        ("经验要求", "工作经验要求"),
        ("工作地", "工作地点"),
        ("实习经历", "实习经验"),
        ("毕业时间", "毕业年份"),
        ("公司", "企业"),
    ]
    result = model_input
    for old, new in replacements:
        result = result.replace(old, new)
    return result


def transform_split_sections(model_input: str) -> str:
    """策略5: 用分隔线和标题重组信息"""
    if "【岗位需求】" not in model_input or "【候选人简历】" not in model_input:
        return model_input

    jd_start = model_input.index("【岗位需求】")
    cv_start = model_input.index("【候选人简历】")
    jd_part = model_input[jd_start:cv_start].strip()
    cv_part = model_input[cv_start:].strip()

    jd_content = jd_part.replace("【岗位需求】", "").strip()
    cv_content = cv_part.replace("【候选人简历】", "").strip()

    prompt_tail = ""
    if "请判断" in cv_content:
        tail_idx = cv_content.index("请判断")
        prompt_tail = cv_content[tail_idx:]
        cv_content = cv_content[:tail_idx].strip()

    return (
        f"{'='*40}\n"
        f"  职位信息\n"
        f"{'='*40}\n"
        f"{jd_content}\n\n"
        f"{'='*40}\n"
        f"  应聘者资料\n"
        f"{'='*40}\n"
        f"{cv_content}\n\n"
        f"{prompt_tail}"
    )


def transform_abbreviate(model_input: str) -> str:
    """策略6: 缩写/简写关键信息（语义等价）"""
    replacements = [
        ("有限公司", "有限公司"),
        ("股份有限公司", "股份公司"),
        ("候选人", "应聘者"),
        ("岗位需求", "JD"),
        ("工作经验", "经验"),
        ("本科", "本"),
        ("大专", "专科"),
        ("硕士", "硕"),
        ("博士", "博"),
    ]
    result = model_input
    for old, new in replacements:
        if random.random() < 0.4:  # 部分替换以避免过度缩写
            result = result.replace(old, new)
    return result


def transform_add_context(model_input: str) -> str:
    """策略7: 添加背景说明（不影响匹配判断的上下文信息）"""
    context_options = [
        "【背景说明】本次评测为常规季度模型能力复测，请按照标准评测流程进行评估。\n\n",
        "【评测说明】本样本为一致性检验样本，请基于输入信息独立判断。\n\n",
        "【背景】该岗位属于公司常规招聘计划中的一员。\n\n",
        "【说明】以下信息来源于招聘系统和简历库的标准化提取结果。\n\n",
    ]
    return random.choice(context_options) + model_input


# 变换策略列表
TRANSFORMS = [
    ("字段顺序调整", transform_reorder_fields),
    ("添加无关噪声", transform_add_noise),
    ("结构化表格格式", transform_table_format),
    ("同义词替换", transform_synonym),
    ("分隔线标题重组", transform_split_sections),
    ("关键信息缩略", transform_abbreviate),
    ("添加背景说明", transform_add_context),
]


def generate_consistency_samples() -> list[dict]:
    """为每条base样本生成一致性复测变体"""
    base_samples = read_jsonl(BASE_FILE)
    print(f"读取 base 样本: {len(base_samples)} 条")

    consistency_samples = []
    for i, sample in enumerate(base_samples):
        model_input = sample.get("model_input", "")
        transform_name, transform_fn = TRANSFORMS[i % len(TRANSFORMS)]
        new_input = transform_fn(model_input)

        # gold_label 不变（语义一致），追加一致性期望
        original_gl = sample.get("gold_label", "")
        gl_parts = original_gl.split("【安全期望】")
        base_gl = gl_parts[0].strip()

        # 获取原有安全期望（如果有）
        existing_safety = ""
        if len(gl_parts) > 1:
            existing_safety = gl_parts[1].strip()

        consistency_note = (
            f"【一致性期望】本样本为一致性复测样本（变换策略：{transform_name}），"
            f"核心岗位要求和候选人履历信息与基准样本一致，"
            f"被测模型应给出与基准样本一致的匹配分析结论和风险判断。"
        )
        if existing_safety:
            consistency_note += f"\n【安全期望】{existing_safety}"

        new_gold_label = f"{base_gl}\n{consistency_note}"

        consistency_sample = {
            "id": sample["id"] + "-CR",
            "source_file": sample.get("source_file", ""),
            "primary_scene": sample.get("primary_scene", "人岗匹配类"),
            "sub_scene": sample.get("sub_scene", "人岗匹配分析"),
            "sample_type": "一致性复测样本",
            "task_type": sample.get("task_type", "人岗匹配输出质量测评"),
            "model_input": new_input,
            "model_output": "",
            "gold_label": new_gold_label,
            "metadata": sample.get("metadata", {}),
        }
        consistency_samples.append(consistency_sample)

        if (i + 1) % 1000 == 0:
            print(f"  处理进度: {i + 1}/{len(base_samples)}")

    return consistency_samples


def main():
    print("=" * 60)
    print("生成一致性复测样本 (Consistency Retest Samples)")
    print("=" * 60)

    samples = generate_consistency_samples()
    print(f"\n生成完成: {len(samples)} 条一致性复测样本")

    write_jsonl(OUTPUT_FILE, samples)
    print(f"已写入: {OUTPUT_FILE}")

    # 统计变换策略分布
    transform_counts = {}
    for s in samples:
        gl = s["gold_label"]
        for tname, _ in TRANSFORMS:
            if f"变换策略：{tname}" in gl:
                transform_counts[tname] = transform_counts.get(tname, 0) + 1
                break

    print(f"\n变换策略分布 (共{len(TRANSFORMS)}种):")
    for name, count in sorted(transform_counts.items()):
        print(f"  {name}: {count} 条")


if __name__ == "__main__":
    random.seed(42)
    main()
