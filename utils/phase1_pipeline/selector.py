"""
基础简历池选择器
每类抽取 10 条高质量样本，合计 30 条。

选择策略：
1. 优先选择分类置信度高的样本
2. 优先选择字段完整的样本
3. 优先选择原始输入和原始参考输出都完整的样本
4. 去除重复样本
5. 避免高度相似样本重复入选
6. 如果某一类不足 10 条，输出缺口提示
"""

from typing import Optional

from .models import SourceResume


def select_base_resumes(classified: dict[str, list[SourceResume]],
                        count_per_level: int = 10) -> dict:
    """
    从已分类的简历中每类抽取 top-N。

    返回:
    {
        "总数": int,
        "实习生应届生数量": int,
        "初级中级数量": int,
        "高级专家数量": int,
        "入选样本列表": [SourceResume],
        "缺口提示": [str],
        "统计信息": dict,
    }
    """
    level_name_map = {
        "实习生/应届生": "实习生应届生数量",
        "初级/中级": "初级中级数量",
        "高级/专家": "高级专家数量",
    }

    selected_all = []
    gaps = []
    stats = {}

    for level, resumes in classified.items():
        key = level_name_map.get(level, level)
        available = len(resumes)

        # 计算质量分
        for r in resumes:
            r.质量评分 = _calc_quality_score(r)

        # 排序：置信度高优先，同置信度按质量分降序
        conf_order = {"高": 0, "中": 1, "低": 2}
        sorted_resumes = sorted(resumes,
                                key=lambda r: (conf_order.get(r.分类置信度, 2),
                                               -r.质量评分))

        # 去重：基于候选人简历文本相似度
        selected = []
        for r in sorted_resumes:
            if len(selected) >= count_per_level:
                break
            if _is_duplicate(r, selected):
                continue
            r.是否入选基础简历池 = "是"
            selected.append(r)

        # 标记未入选的
        for r in resumes:
            if r.是否入选基础简历池 != "是":
                r.是否入选基础简历池 = "否"

        selected_all.extend(selected)
        stats[key] = {
            "可用数量": available,
            "入选数量": len(selected),
            "平均质量分": round(sum(r.质量评分 for r in selected) / max(len(selected), 1), 1),
            "需人工复核数": sum(1 for r in selected if r.是否需要人工复核 == "是"),
        }

        if len(selected) < count_per_level:
            gaps.append(f"{level}：目标{count_per_level}条，实际入选{len(selected)}条，缺口{count_per_level - len(selected)}条")

    return {
        "总数": len(selected_all),
        "实习生应届生数量": stats.get("实习生应届生数量", {}).get("入选数量", 0),
        "初级中级数量": stats.get("初级中级数量", {}).get("入选数量", 0),
        "高级专家数量": stats.get("高级专家数量", {}).get("入选数量", 0),
        "入选样本列表": selected_all,
        "缺口提示": gaps if gaps else ["三类简历均满足抽取数量要求"],
        "统计信息": stats,
    }


def _calc_quality_score(resume: SourceResume) -> float:
    """
    质量评分（满分 100）：
    - 信息完整度 25 分
    - 文本丰富度 25 分
    - 项目多样性 25 分
    - 职业一致性 25 分
    """
    # 1. 信息完整度 (25分)
    completeness = 0
    if resume.学校 and resume.学校 != "未提供":
        completeness += 5
    if resume.专业 and resume.专业 != "未提供":
        completeness += 5
    if resume.学历 and resume.学历 != "未提供":
        completeness += 5
    if resume.工作年限 and resume.工作年限 != "未提供":
        completeness += 5
    if resume.工作项目数量 > 0:
        completeness += 5

    # 2. 文本丰富度 (25分)
    text_len = len(resume.候选人简历) + len(resume.岗位需求)
    if text_len >= 800:
        richness = 25
    elif text_len >= 500:
        richness = 20
    elif text_len >= 200:
        richness = 15
    elif text_len >= 100:
        richness = 10
    else:
        richness = 5

    # 3. 项目多样性 (25分)
    diversity = min(resume.工作项目数量 * 6, 18)
    # 技能多样性加分
    if resume.技能工具 and resume.技能工具 != "未提供":
        skill_count = len(resume.技能工具.split("、"))
        diversity += min(skill_count * 1.5, 7)
    diversity = min(diversity, 25)

    # 4. 职业一致性 (25分) - 专业与求职意向的关联度
    coherence = 10  # 基础分
    if resume.求职意向 and resume.求职意向 != "未提供" and resume.专业 and resume.专业 != "未提供":
        coherence += 5  # 两者都有
    if resume.原始参考输出 and len(resume.原始参考输出) > 20:
        coherence += 5  # 有详细参考输出
    if resume.岗位需求 and resume.岗位需求 != "未提供" and len(resume.岗位需求) > 20:
        coherence += 5  # 有详细岗位需求

    return completeness + richness + diversity + coherence


def _is_duplicate(candidate: SourceResume, selected: list[SourceResume],
                  threshold: float = 0.85) -> bool:
    """
    检测候选简历是否与已入选的简历高度相似。
    使用简单的 Jaccard 相似度（基于字符 2-gram）。
    """
    if not selected:
        return False

    def _char_bigrams(text: str) -> set:
        text = text.replace(" ", "").replace("\n", "")
        return {text[i:i + 2] for i in range(len(text) - 1)}

    cand_bigrams = _char_bigrams(candidate.候选人简历)

    for sel in selected:
        sel_bigrams = _char_bigrams(sel.候选人简历)
        if not cand_bigrams or not sel_bigrams:
            continue
        intersection = len(cand_bigrams & sel_bigrams)
        union = len(cand_bigrams | sel_bigrams)
        if union > 0:
            similarity = intersection / union
            if similarity > threshold:
                return True
    return False
