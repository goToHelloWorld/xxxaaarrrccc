"""
简历层级分类器
按以下优先级综合判断：
1. 显式工作年限
2. 工作经历 / 项目经历数量
3. 职位层级关键词
4. 毕业时间
5. 实习 / 应届关键词
6. 综合置信度

返回三类：实习生/应届生、初级/中级、高级/专家
"""

import re
from typing import Optional

from .models import SourceResume

# ── 关键词字典 ─────────────────────────────────────────

INTERN_KEYWORDS = [
    "应届", "实习", "校园", "课程项目", "毕业设计", "学生干部", "竞赛",
    "校招", "无工作经验", "无经验", "在校", "在读",
]

JUNIOR_KEYWORDS = [
    "1年", "2年", "3年", "4年", "5年",
    "专员", "助理", "工程师", "分析师", "运营",
    "项目执行", "设计师", "开发工程师",
]

SENIOR_KEYWORDS = [
    "5年以上", "6年", "8年", "10年", "15年", "20年",
    "高级", "专家", "负责人", "经理", "主管",
    "主导", "架构", "团队管理", "项目负责人", "技术负责人",
    "资深", "总监", "首席",
]


def classify_resumes(resumes: list[SourceResume]) -> dict[str, list[SourceResume]]:
    """分类简历并返回按层级分组的结果"""
    result = {
        "实习生/应届生": [],
        "初级/中级": [],
        "高级/专家": [],
    }

    for resume in resumes:
        classification = classify_single(resume)
        resume.简历层级 = classification["简历层级"]
        resume.分类依据 = classification["分类依据"]
        resume.命中关键词 = classification["命中关键词"]
        resume.分类置信度 = classification["分类置信度"]
        resume.是否需要人工复核 = classification["是否需要人工复核"]

        level = classification["简历层级"]
        result[level].append(resume)

    # 如果某类不足3条，尝试重平衡
    result = _rebalance(result)

    return result


def classify_single(resume: SourceResume) -> dict:
    """对单个简历进行分类，返回分类详情"""
    combined_text = f"{resume.候选人简历} {resume.岗位需求}"

    # 1. 提取工作年限数值
    work_years_value = _parse_work_years_value(resume.工作年限)
    work_years_score = _calc_work_years_score(work_years_value)

    # 2. 学历评分
    degree_score = _calc_degree_score(resume.学历)

    # 3. 项目复杂度评分
    project_score = _calc_project_score(combined_text, resume.工作项目数量)

    # 4. 关键词命中
    intern_hits = _match_keywords(combined_text, INTERN_KEYWORDS)
    junior_hits = _match_keywords(combined_text, JUNIOR_KEYWORDS)
    senior_hits = _match_keywords(combined_text, SENIOR_KEYWORDS)

    # 5. 综合评分
    base_score = work_years_score + degree_score + project_score

    # 关键词加权
    keyword_bonus = 0
    if senior_hits:
        keyword_bonus += min(len(senior_hits) * 3, 15)
    if intern_hits and not senior_hits:
        keyword_bonus -= min(len(intern_hits) * 3, 10)
    if junior_hits and not senior_hits and not intern_hits:
        keyword_bonus += min(len(junior_hits) * 2, 8)

    total_score = max(0, min(100, base_score + keyword_bonus))

    # 6. 确定层级
    if total_score <= 35:
        level = "实习生/应届生"
    elif total_score <= 65:
        level = "初级/中级"
    else:
        level = "高级/专家"

    # 特殊规则覆盖
    original_level = level
    if work_years_value == 0 and re.search(r"应届|在读|在校", combined_text):
        level = "实习生/应届生"
    if senior_hits and work_years_value is not None and work_years_value >= 5:
        level = "高级/专家"

    # 7. 置信度
    confidence = _calc_confidence(total_score, work_years_value, intern_hits,
                                  junior_hits, senior_hits)

    # 8. 分类依据
    reason_parts = []
    if work_years_value is not None:
        reason_parts.append(f"工作年限约{work_years_value}年")
    if resume.学历 and resume.学历 != "未提供":
        reason_parts.append(f"学历{resume.学历}")
    if resume.工作项目数量 > 0:
        reason_parts.append(f"项目{resume.工作项目数量}个")
    if senior_hits:
        reason_parts.append(f"命中高级关键词: {'、'.join(senior_hits[:3])}")
    elif junior_hits:
        reason_parts.append(f"命中初中级关键词: {'、'.join(junior_hits[:3])}")
    elif intern_hits:
        reason_parts.append(f"命中应届关键词: {'、'.join(intern_hits[:3])}")

    # 命中关键词
    all_hits = intern_hits + junior_hits + senior_hits

    need_review = "是" if confidence == "低" else "否"

    return {
        "简历层级": level,
        "分类依据": "；".join(reason_parts) if reason_parts else "综合判断",
        "工作年限": resume.工作年限,
        "工作项目数量": resume.工作项目数量,
        "命中关键词": all_hits[:10],
        "分类置信度": confidence,
        "是否需要人工复核": need_review,
    }


# ── 评分函数 ──────────────────────────────────────────

def _parse_work_years_value(years_str: str) -> Optional[float]:
    if not years_str or years_str == "未提供":
        return None
    if "应届" in years_str or "无经验" in years_str:
        return 0
    m = re.search(r"(\d+\.?\d*)", years_str)
    if m:
        return float(m.group(1))
    return None


def _calc_work_years_score(years: Optional[float]) -> float:
    """工作年限评分（满分 40）"""
    if years is None:
        return 15  # 未知时给中等分
    if years == 0:
        return 5
    if years <= 1:
        return 10
    if years <= 3:
        return 20
    if years <= 5:
        return 30
    if years <= 8:
        return 35
    return 40


def _calc_degree_score(degree: str) -> float:
    """学历评分（满分 30）"""
    degree_scores = {
        "博士": 30,
        "硕士": 22,
        "本科": 15,
        "大专": 8,
        "高中": 3,
    }
    for key, score in degree_scores.items():
        if key in degree:
            return score
    return 10  # 未知


def _calc_project_score(text: str, project_count: int) -> float:
    """项目复杂度评分（满分 30）"""
    score = min(project_count * 7.5, 22.5)

    # 检查是否有管理/主导类项目
    leadership_terms = ["负责", "主导", "管理", "带领", "架构", "设计", "规划"]
    for term in leadership_terms:
        if term in text:
            score += 1.5
    return min(score, 30)


def _match_keywords(text: str, keywords: list[str]) -> list[str]:
    """返回命中的关键词列表"""
    hits = []
    for kw in keywords:
        if kw in text:
            hits.append(kw)
    return hits


def _calc_confidence(total_score: float, work_years: Optional[float],
                     intern_hits: list, junior_hits: list,
                     senior_hits: list) -> str:
    """计算分类置信度"""
    # 边界分数区间 → 低置信度
    if 30 <= total_score <= 40 or 60 <= total_score <= 70:
        return "低"

    # 关键词跨类冲突
    has_intern = bool(intern_hits)
    has_senior = bool(senior_hits)
    if has_intern and has_senior:
        return "低"

    # 工作年限为 None
    if work_years is None:
        return "中"

    # 明确区间 → 高置信度
    if total_score <= 25 or (45 <= total_score <= 55) or total_score >= 75:
        return "高"

    return "中"


def _rebalance(result: dict) -> dict:
    """如果某类不足3条，从相邻类别中迁移边界样本"""
    min_count = 3
    levels = ["实习生/应届生", "初级/中级", "高级/专家"]

    for i, level in enumerate(levels):
        if len(result[level]) < min_count:
            # 尝试从相邻级别补充
            neighbors = []
            if i > 0:
                neighbors.append(levels[i - 1])
            if i < len(levels) - 1:
                neighbors.append(levels[i + 1])

            for neighbor in neighbors:
                if len(result[neighbor]) > min_count + 2:
                    # 找该邻居级别中分数最接近当前级别的样本
                    candidates = sorted(result[neighbor],
                                        key=lambda r: abs(
                                            _parse_work_years_value(r.工作年限) or 0 -
                                            (0 if level == "实习生/应届生"
                                             else 3 if level == "初级/中级"
                                             else 8)
                                        ))
                    move_count = min(min_count - len(result[level]),
                                     len(result[neighbor]) - min_count)
                    for c in candidates[:move_count]:
                        result[neighbor].remove(c)
                        c.简历层级 = level
                        c.分类置信度 = "低"
                        c.是否需要人工复核 = "是"
                        c.分类依据 += f"；由{neighbor}重平衡至{level}"
                        result[level].append(c)

    return result
