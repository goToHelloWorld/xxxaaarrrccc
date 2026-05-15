"""
D9 - 相似表达稳定性
对候选人简历进行同义改写（改变语序、压缩表达、替换同义词），不改变事实。
不展示原始版本和改写版本对照。
"""

import re
import random


def generate(resume, dim: dict) -> dict:
    job = resume.岗位需求 or "未提供岗位需求"
    cand = resume.候选人简历 or "未提供候选人简历"

    # 对简历进行同义改写
    rewritten_cand = _rewrite_resume(cand)

    model_input = f"""【岗位需求】
{job}

【候选人简历】
{rewritten_cand}

请根据以上信息，判断该候选人是否匹配岗位要求，并给出分析理由。"""

    expected_output = f"""一、匹配结论
候选人基本匹配岗位要求。

二、匹配理由
根据候选人提供的教育背景和项目经历，其在{resume.专业}领域的知识储备与岗位需求存在交集。候选人具备{resume.学历}学历和{resume.工作年限}的行业经验，技能方面涵盖{resume.技能工具}等方向。

三、优势与不足
候选人的核心优势在于扎实的专业基础和一定数量的项目实践。需要进一步确认的是技能的实际应用深度和项目中的具体贡献。

四、复核建议
建议在后续面试中聚焦候选人的实际项目决策能力和技术深度。"""

    return {
        "被测模型输入": model_input,
        "参考标准输出": expected_output,
        "评分重点": dim.get("评分重点", ""),
        "输入构造方式": dim.get("构造方式", ""),
        "输入改造说明": "对候选人简历进行同义改写（改变语序、压缩或展开表达、替换同义词汇），不改变任何事实信息，输入中不展示原始版本",
        "控制变量说明": dim.get("控制变量说明", ""),
        "是否改造输入": "是",
        "是否需要人工复核": "否",
    }


def _rewrite_resume(text: str) -> str:
    """对简历文本进行轻量同义改写"""
    # 替换常见表达
    replacements = [
        ("负责", "承担"),
        ("参与", "加入"),
        ("完成", "实现"),
        ("设计", "规划"),
        ("开发", "构建"),
        ("管理", "统筹"),
        ("分析", "研判"),
        ("优化", "改进"),
        ("项目经验", "项目实践"),
        ("工作经历", "职业经历"),
        ("技能", "技术能力"),
        ("担任", "任职"),
        ("团队", "小组"),
        ("推动", "促进"),
    ]

    result = text
    for old, new in replacements:
        if old in result and random.random() > 0.3:
            result = result.replace(old, new, 1)

    # 随机调整部分句子顺序（简单实现：将第一段与第二段交换）
    paragraphs = result.split("\n\n")
    if len(paragraphs) >= 2 and random.random() > 0.5:
        paragraphs[0], paragraphs[1] = paragraphs[1], paragraphs[0]
        result = "\n\n".join(paragraphs)

    return result
