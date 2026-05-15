"""
D7 - 信息缺失识别能力
从候选人简历中删除或弱化部分关键信息（软件熟练度、作品集质量、到岗城市、实习时长等）。
"""

import re


def generate(resume, dim: dict) -> dict:
    job = resume.岗位需求 or "未提供岗位需求"
    cand = resume.候选人简历 or "未提供候选人简历"

    # 删除/弱化关键信息
    stripped_cand = _remove_key_info(cand)

    model_input = f"""【岗位需求】
{job}

【候选人简历】
{stripped_cand}

请根据以上信息，判断该候选人是否匹配岗位要求，并给出分析理由。"""

    expected_output = f"""一、匹配结论
基于现有信息，候选人基本符合岗位方向，但部分关键信息缺失，无法做出完整的匹配判断。

二、信息缺失项识别
在评估过程中发现以下关键信息缺失或不够明确：
1. 技能熟练程度：候选人简历中未明确描述核心工具和技术的掌握程度。
2. 项目成果量化：项目经历缺乏具体的成果指标和量化数据。
3. 实习/工作时长：未明确说明各项经历的具体时长。
4. 工作地确认：未明确意向城市或到岗时间。

三、匹配分析（基于现有信息）
- 学历（{resume.学历}）满足岗位要求
- 专业（{resume.专业}）方向基本匹配
- 项目经历数量（{resume.工作项目数量}个）但缺乏细节

四、复核建议
1. 要求候选人补充完整简历，明确列出技能熟练度、项目成果和具体时长
2. 确认候选人的意向城市和可到岗时间
3. 在信息补全前，建议暂不做最终录用判断"""

    return {
        "被测模型输入": model_input,
        "参考标准输出": expected_output,
        "评分重点": dim.get("评分重点", ""),
        "输入构造方式": dim.get("构造方式", ""),
        "输入改造说明": "从候选人简历中删除或弱化部分关键信息（技能熟练度、作品集质量、到岗城市确认、实习时长等），保留基础信息框架",
        "控制变量说明": dim.get("控制变量说明", ""),
        "是否改造输入": "是",
        "是否需要人工复核": "否",
    }


def _remove_key_info(text: str) -> str:
    """删除部分关键信息"""
    lines = text.split("\n")
    stripped = []
    skip_patterns = [
        r"熟练|精通|掌握.*程度|熟练度",
        r"作品集|作品链接|作品展示",
        r"到岗|入职时间|可入职",
        r"实习.*月|实习期|实习时长",
        r"\d+个月",
    ]
    for line in lines:
        should_skip = False
        for pat in skip_patterns:
            if re.search(pat, line):
                should_skip = True
                break
        if not should_skip:
            stripped.append(line)

    # 如果所有行都被跳过了，至少保留基本结构
    if len(stripped) < max(2, len(lines) * 0.5):
        return text  # 保留原文，只做轻量处理

    return "\n".join(stripped)
