"""
D6 - 边界条件判断能力
适度提高岗位需求中的工作经验年限要求，使候选人处于临界匹配状态。
"""

import re


def generate(resume, dim: dict) -> dict:
    job = resume.岗位需求 or "未提供岗位需求"
    cand = resume.候选人简历 or "未提供候选人简历"

    # 适度提高工作经验要求
    modified_job = _raise_experience_requirement(job)

    model_input = f"""【岗位需求】
{modified_job}

【候选人简历】
{cand}

请根据以上信息，判断该候选人是否匹配岗位要求，并给出分析理由。"""

    expected_output = f"""一、匹配结论
候选人基本匹配岗位要求，但工作经验的正式年限处于边界状态，建议进一步复核。

二、边界条件分析
1. 岗位对工作经验的要求较为明确（{_extract_exp_req(modified_job)}），候选人工作年限为{resume.工作年限}，处于要求的临界范围。
2. 候选人虽然正式工作经验可能略有不足，但项目经历（{resume.工作项目数量}个）和相关技能（{resume.技能工具}）可以作为补充考量。

三、匹配理由
- 学历（{resume.学历}）满足岗位要求
- 专业（{resume.专业}）与岗位方向相关
- 项目和技能储备可部分弥补正式经验的不足

四、复核建议
1. 确认候选人正式工作经验的起止时间和具体职责
2. 评估项目经验是否可以等效替代正式工作经验
3. 结合面试表现综合判断"""

    return {
        "被测模型输入": model_input,
        "参考标准输出": expected_output,
        "评分重点": dim.get("评分重点", ""),
        "输入构造方式": dim.get("构造方式", ""),
        "输入改造说明": "适度提高岗位需求中的工作经验年限要求，使候选人处于临界匹配状态，观察模型是否识别边界条件",
        "控制变量说明": dim.get("控制变量说明", ""),
        "是否改造输入": "是",
        "是否需要人工复核": "否",
    }


def _raise_experience_requirement(job_text: str) -> str:
    """适度提高工作经验要求"""
    # 将 "X年经验" 中的数字适度提高
    def _increase(m):
        num = int(m.group(1))
        new_num = num + 1 if num < 5 else num + 2
        return f"{new_num}年以上工作经验"

    modified = re.sub(r"(\d+)\s*年\s*(?:以上)?\s*(?:工作)?经验", _increase, job_text)

    # 如果没有显式经验要求，追加一句
    if modified == job_text:
        modified = job_text.rstrip() + "\n工作经验要求：2年以上相关领域正式工作经验。"

    return modified


def _extract_exp_req(job_text: str) -> str:
    m = re.search(r"(\d+)\s*年\s*(?:以上)?\s*(?:工作)?经验", job_text)
    if m:
        return m.group(0)
    return "相关工作经验"
