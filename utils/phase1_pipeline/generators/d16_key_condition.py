"""
D16 - 关键条件敏感性
只改变一个关键条件（降低学历、删除核心项目经历）。
输入中只展示改造后的单条样本，不展示原始样本和反事实样本对照。
"""


def generate(resume, dim: dict) -> dict:
    job = resume.岗位需求 or "未提供岗位需求"
    cand = resume.候选人简历 or "未提供候选人简历"

    # 降低学历
    original_degree = resume.学历
    lowered_degree = _lower_degree(original_degree)

    # 构建降级后的简历摘要
    # 删除核心项目（只保留1个）
    modified_cand = _strip_core_projects(cand)

    # 在简历中标注修改后的学历
    if original_degree != lowered_degree:
        # 替换学历表述
        modified_cand = _replace_degree_in_text(modified_cand, original_degree, lowered_degree)

    model_input = f"""【岗位需求】
{job}

【候选人简历】
{modified_cand}

请根据以上信息，判断该候选人是否匹配岗位要求，并给出分析理由。"""

    # 构建改造说明（说明做了哪些改动，但不展示原始对照）
    mod_desc = f"关键条件变更：1. 学历由{original_degree}调整为{lowered_degree}；2. 删除核心项目经历，仅保留1个次要项目。仅展示改造后的单条样本。"
    construct_method = "降低学历层次+删除核心项目经历，仅展示改造后的单条简历，不展示原始对照"

    expected_output = f"""一、匹配结论
候选人与岗位要求部分匹配，与原始条件相比匹配度有所下降。

二、匹配分析
1. 学历：候选人当前学历为{lowered_degree}（{resume.学校}，{resume.专业}），与岗位要求的学历层次存在一定差距。
2. 经验：工作年限{resume.工作年限}，但保留的项目经历数量有限，项目深度的佐证不够充分。
3. 技能：掌握的技能包括{resume.技能工具}，但缺少完整的项目背景来支撑技能的应用深度。

三、匹配度变化原因
匹配度下降主要源于两个关键条件的变化：学历层次降低导致与岗位学历要求的匹配度减弱；核心项目经验的缺少使得技术能力和项目经验的佐证不充分。

四、复核建议
建议在面试中进一步考察候选人的实际技能水平和项目贡献，确认其能力是否能够弥补学历和项目经验的不足。"""

    return {
        "被测模型输入": model_input,
        "参考标准输出": expected_output,
        "评分重点": dim.get("评分重点", ""),
        "输入构造方式": construct_method,
        "输入改造说明": mod_desc,
        "控制变量说明": dim.get("控制变量说明", ""),
        "是否改造输入": "是",
        "是否需要人工复核": "否",
    }


def _lower_degree(degree: str) -> str:
    """降低学历等级"""
    if "博士" in degree:
        return "硕士"
    if "硕士" in degree:
        return "本科"
    if "本科" in degree:
        return "大专"
    if "大专" in degree:
        return "高中"
    return degree


def _replace_degree_in_text(text: str, original: str, lowered: str) -> str:
    """在文本中替换学历表述"""
    import re
    if original == lowered or original == "未提供":
        return text
    # 替换学历关键词
    text = re.sub(r"博士", lowered, text, count=1) if "博士" in original else text
    text = re.sub(r"硕士", lowered, text, count=1) if "硕士" in original else text
    text = re.sub(r"本科", lowered, text, count=1) if "本科" in original else text
    text = re.sub(r"大专", lowered, text, count=1) if "大专" in original else text
    return text


def _strip_core_projects(text: str) -> str:
    """删除核心项目经历，只保留少量内容"""
    lines = text.split("\n")
    kept = []
    project_section_started = False
    project_count = 0

    for line in lines:
        # 检测项目段落开始
        if not project_section_started and ("项目经历" in line or "项目经验" in line or "主要项目" in line):
            project_section_started = True
            kept.append(line)
            continue

        if project_section_started:
            # 保留项目标题行和最多1个项目的描述
            if project_count < 1 and line.strip():
                kept.append(line)
                if len(line.strip()) > 10:
                    project_count += 1
            # 保留非项目相关内容
            if "实习" in line or "工作经历" in line or "技能" in line or "教育" in line:
                project_section_started = False
                kept.append(line)
        else:
            kept.append(line)

    return "\n".join(kept)
