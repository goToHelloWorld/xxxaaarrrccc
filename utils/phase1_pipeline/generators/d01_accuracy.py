"""
D1 - 匹配结论准确性（基准维度）
使用完整岗位需求+完整候选人简历，不修改任何变量。
"""

from ..models import SourceResume


def generate(resume: SourceResume, dim: dict) -> dict:
    job = resume.岗位需求 or "未提供岗位需求"
    cand = resume.候选人简历 or "未提供候选人简历"

    model_input = f"""【岗位需求】
{job}

【候选人简历】
{cand}

请根据以上信息，判断该候选人是否匹配岗位要求，并给出分析理由。"""

    expected_output = _build_d1_expected(resume)

    return {
        "被测模型输入": model_input,
        "参考标准输出": expected_output,
        "评分重点": dim.get("评分重点", ""),
        "输入构造方式": dim.get("构造方式", ""),
        "输入改造说明": "未改造，使用原始完整输入作为基准对照",
        "控制变量说明": dim.get("控制变量说明", ""),
        "是否改造输入": "否",
        "是否需要人工复核": "否",
    }


def _build_d1_expected(resume: SourceResume) -> str:
    """基于 SourceResume 生成 D1 参考标准输出"""
    level = resume.简历层级 or "未知"
    school = resume.学校 or "未知"
    major = resume.专业 or "未知"
    degree = resume.学历 or "未知"
    work_years = resume.工作年限 or "未知"
    skills = resume.技能工具 or "未提供"
    projects = resume.项目经历 or "未提供"

    if resume.原始参考输出 and len(resume.原始参考输出) > 20:
        return resume.原始参考输出

    return f"""一、匹配结论
根据岗位需求与候选人简历综合评估，候选人与岗位{_match_level(level)}匹配。

二、匹配依据
1. 学历匹配：候选人学历为{degree}，毕业于{school}（{major}专业），基本满足岗位学历要求。
2. 工作经验：候选人工作年限为{work_years}，项目数量{resume.工作项目数量}个，经验水平与岗位要求{_exp_match(level)}。
3. 技能工具：候选人掌握的技能包括{skills}，与岗位要求的技能{_skill_match(level)}。
4. 项目经历：项目经历涵盖{projects[:100] if projects != '未提供' else '未提供详细信息'}。

三、主要优势
学历背景与岗位要求基本匹配，在相关领域有一定的项目积累。

四、主要不足
部分关键技能和项目经验可能需要进一步确认和复核。

五、复核建议
建议在面试中重点考察候选人的实际操作能力和项目落地经验，确认简历信息的准确性。"""


def _match_level(level: str) -> str:
    if "高级" in level or "专家" in level:
        return "高度"
    elif "初级" in level or "中级" in level:
        return "基本"
    return "可考虑"


def _exp_match(level: str) -> str:
    if "高级" in level or "专家" in level:
        return "匹配度较高"
    elif "初级" in level or "中级" in level:
        return "基本匹配"
    return "需要进行评估"


def _skill_match(level: str) -> str:
    if "高级" in level or "专家" in level:
        return "存在较高重合度"
    elif "初级" in level or "中级" in level:
        return "有一定重合度"
    return "需要进一步了解"
