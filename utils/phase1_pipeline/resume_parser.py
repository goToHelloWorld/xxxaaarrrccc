"""
标准化简历解析器
从原始输入中提取岗位需求、候选人简历，并尽可能解析为 SourceResume 结构化字段。
解析失败的字段填"未提供"，但保留原始输入和原始参考输出。
"""

import re
from typing import Optional

from .models import RawSample, SourceResume


# 已知中国城市列表（用于解析意向城市）
KNOWN_CITIES = [
    "北京", "上海", "广州", "深圳", "杭州", "南京", "成都", "武汉", "西安", "重庆",
    "天津", "苏州", "长沙", "郑州", "东莞", "青岛", "沈阳", "宁波", "昆明", "合肥",
    "大连", "厦门", "福州", "济南", "无锡", "佛山", "长春", "哈尔滨", "石家庄", "南昌",
    "贵阳", "南宁", "太原", "兰州", "乌鲁木齐", "呼和浩特", "银川", "海口", "拉萨", "西宁",
]

# 学历关键词
DEGREE_PATTERNS = [
    (r"博士|博士研究生|Ph\.?D", "博士"),
    (r"硕士|硕士研究生|MBA|EMBA|Master", "硕士"),
    (r"本科|学士|Bachelor|大学本科", "本科"),
    (r"大专|专科|职业学院|高职", "大专"),
    (r"高中|中专|技校|职高", "高中"),
]

# 技能关键词库
SKILL_KEYWORDS = [
    "Python", "Java", "C++", "JavaScript", "TypeScript", "Go", "Rust", "SQL", "R",
    "MATLAB", "SPSS", "Stata", "SAS", "Excel", "Tableau", "Power BI",
    "ArcGIS", "CAD", "SketchUp", "BIM", "Revit", "Photoshop", "Illustrator",
    "项目管理", "团队管理", "数据分析", "机器学习", "深度学习", "自然语言处理",
    "需求分析", "系统设计", "架构设计", "代码审查", "测试", "运维", "DevOps",
    "Docker", "Kubernetes", "AWS", "Azure", "Linux", "Git", "CI/CD",
    "沟通协调", "跨部门协作", "客户对接", "方案撰写", "汇报演讲",
    "英语", "日语", "韩语", "德语", "法语", "普通话",
    "会计", "财务分析", "审计", "税务", "风控", "合规",
    "运营管理", "市场推广", "品牌策划", "用户研究", "产品设计",
    "Figma", "Sketch", "Axure", "JIRA", "Confluence",
]


def parse_resumes(raw_samples: list[RawSample]) -> list[SourceResume]:
    """批量解析原始样本为 SourceResume 列表"""
    resumes = []
    for sample in raw_samples:
        try:
            resume = parse_single(sample)
            resumes.append(resume)
        except Exception:
            # 解析失败时保留最小信息
            resume = SourceResume(
                原始简历编号=f"RES-{len(resumes) + 1:04d}",
                原始样本编号=sample.原始样本编号,
                岗位需求="",
                候选人简历=sample.原始输入,
                原始参考输出=sample.原始参考输出,
                是否需要人工复核="是",
            )
            resumes.append(resume)
    return resumes


def parse_single(raw: RawSample) -> SourceResume:
    """将单条原始样本解析为 SourceResume"""
    text = raw.原始输入

    # 1. 分离岗位需求和候选人简历
    job_req, candidate_resume = _split_sections(text)

    # 2. 解析简历各字段（优先从候选人简历部分解析，其次从全文）
    school = _extract_school(candidate_resume) or _extract_school(text)
    major = _extract_major(candidate_resume) or _extract_major(text)
    degree = _extract_degree(candidate_resume) or _extract_degree(text)
    grad_year = _extract_grad_year(candidate_resume) or _extract_grad_year(text)
    job_intent = _extract_job_intent(candidate_resume) or _extract_job_intent(text)
    city = _extract_city(candidate_resume) or _extract_city(text) or _extract_city(job_req)
    work_years = _extract_work_years(candidate_resume) or _extract_work_years(text)
    skills = _extract_skills(candidate_resume) or _extract_skills(text)
    projects = _extract_projects(candidate_resume) or _extract_projects(text)
    internship = _extract_internship(candidate_resume)
    work_exp = _extract_work_experience(candidate_resume)

    # 3. 判断隐私脱敏状态
    privacy_status = _detect_privacy_status(candidate_resume)

    resume_id = f"RES-{raw.原始样本编号}" if raw.原始样本编号 else f"RES-{_hash_text(text)[:8]}"

    return SourceResume(
        原始简历编号=resume_id,
        原始样本编号=raw.原始样本编号,
        学校=school or "未提供",
        专业=major or "未提供",
        学历=degree or "未提供",
        毕业时间=grad_year or "未提供",
        求职意向=job_intent or "未提供",
        意向城市=city or "未提供",
        工作年限=work_years or "未提供",
        工作项目数量=len(projects) if projects else 0,
        项目经历=_join_projects(projects) if projects else "未提供",
        实习经历=internship or "未提供",
        工作经历=work_exp or "未提供",
        技能工具="、".join(skills) if skills else "未提供",
        岗位需求=job_req or "未提供",
        候选人简历=candidate_resume or text,
        原始参考输出=raw.原始参考输出 or "",
        隐私脱敏状态=privacy_status,
    )


# ── 文本分段 ──────────────────────────────────────────

def _split_sections(text: str) -> tuple[str, str]:
    """将输入文本分离为 (岗位需求, 候选人简历)"""
    job_req = ""
    candidate = ""

    # 尝试多种分隔标记
    patterns = [
        r"【岗位需求】\s*([\s\S]*?)(?=【候选人简历】|【候选|【简历|$)",
        r"【岗位要求】\s*([\s\S]*?)(?=【候选人简历】|【候选|【简历|$)",
        r"【职位描述】\s*([\s\S]*?)(?=【候选人简历】|【候选|【简历|$)",
        r"#+\s*岗位需求[：:]*\s*([\s\S]*?)(?=#+\s*候选|#+\s*简历|$)",
        r"岗位需求[：:]\s*([\s\S]*?)(?=候选人简历|候选|简历[：:]|$)",
    ]

    for pat in patterns:
        m = re.search(pat, text)
        if m:
            job_req = m.group(1).strip()
            break

    cand_patterns = [
        r"【候选人简历】\s*([\s\S]*)",
        r"【候选】\s*([\s\S]*)",
        r"【简历】\s*([\s\S]*)",
        r"#+\s*候选人简历[：:]*\s*([\s\S]*)",
        r"候选人简历[：:]\s*([\s\S]*)",
        r"候选[：:]\s*([\s\S]*)",
    ]

    for pat in cand_patterns:
        m = re.search(pat, text)
        if m:
            candidate = m.group(1).strip()
            break

    # 如果没有明确的岗位需求标记，尝试从全文推断
    if not job_req and not candidate:
        # 尝试按段落分割：前半段可能是岗位，后半段是简历
        paragraphs = text.split("\n\n")
        if len(paragraphs) >= 2:
            job_req = paragraphs[0].strip()
            candidate = "\n\n".join(paragraphs[1:]).strip()

    return job_req, candidate


# ── 字段提取 ──────────────────────────────────────────

def _extract_school(text: str) -> Optional[str]:
    patterns = [
        r"学校[：:]\s*([^\s，,。\n]+)",
        r"毕业[于院校]?\s*[：:]?\s*([^\s，,。\n]{2,20}(?:大学|学院|University|College)[^\s，,。\n]*)",
        r"([^\s，,。\n]{2,20}(?:大学|学院|University|College))",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = m.group(1).strip()
            if len(val) >= 3:
                return val
    return None


def _extract_major(text: str) -> Optional[str]:
    patterns = [
        r"专业[：:]\s*([^\s，,。\n]+)",
        r"就读[于]?\s*[^\s，,。]+专业[：:]?\s*([^\s，,。\n]+)",
        r"([^\s，,。\n]{2,30}(?:学|工程|技术|管理|设计|艺术|法律|经济|文学|理学|工学|医学|农学))专业",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = m.group(1).strip()
            if 2 <= len(val) <= 30:
                return val
    return None


def _extract_degree(text: str) -> Optional[str]:
    for pat, label in DEGREE_PATTERNS:
        if re.search(pat, text):
            return label
    return None


def _extract_grad_year(text: str) -> Optional[str]:
    patterns = [
        r"毕业时间[：:]\s*(\d{4}[./-]?\d{0,2})",
        r"(\d{4})\s*年\s*(?:毕业|届)",
        r"(\d{4})\s*[-–—至到]\s*(?:今|至今|现在|\d{4})",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            year = m.group(1)[:4]
            if year.isdigit() and 1990 <= int(year) <= 2030:
                return year
    return None


def _extract_job_intent(text: str) -> Optional[str]:
    patterns = [
        r"(?:求职意向|期望岗位|目标职位|意向岗位|应聘岗位|应聘职位)[：:]\s*([^\n，。]+)",
        r"期望从事[：:]?\s*([^\n，。]+)",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return m.group(1).strip()[:50]
    return None


def _extract_city(text: str) -> Optional[str]:
    patterns = [
        r"(?:期望城市|意向城市|工作地|所在地|城市)[：:]\s*([^\s，,。\n]+)",
        r"(?:期望|意向|工作)[在在地点]*[：:]?\s*([^\s，,。\n]{2,4}(?:市|省))",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = m.group(1).strip()
            for city in KNOWN_CITIES:
                if city in val:
                    return city
            return val[:20]
    # 从文本中匹配已知城市
    for city in KNOWN_CITIES:
        if city in text:
            return city
    return None


def _extract_work_years(text: str) -> Optional[str]:
    # 显式工作年限
    patterns = [
        r"(\d+)\s*年\s*(?:以上)?\s*(?:工作|相关|行业|岗位)?\s*(?:经验|经历)",
        r"工作\s*(\d+)\s*年",
        r"(\d+)\s*[-–—至到]\s*(\d+)\s*年工作经验",
        r"工作年限[：:]\s*(\d+)\s*年",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            years = m.group(1)
            return f"{years}年"

    # 应届标识
    if re.search(r"应届|无工作经验|没有工作|工作经验.*无|无.*工作经验", text):
        return "应届/无经验"

    # 从时间范围推断
    range_pat = r"(\d{4})\s*[-–—至到]\s*(今|至今|现在|\d{4})"
    matches = re.findall(range_pat, text)
    if matches:
        total_years = 0
        for start, end in matches:
            start_y = int(start[:4])
            end_y = 2026 if end in ("今", "至今", "现在") else int(end[:4])
            total_years += max(0, end_y - start_y)
        if total_years > 0:
            return f"约{total_years}年"

    return None


def _extract_skills(text: str) -> list[str]:
    found = []
    for skill in SKILL_KEYWORDS:
        if skill.lower() in text.lower() or skill in text:
            found.append(skill)
    return found


def _extract_projects(text: str) -> list[dict]:
    """从简历文本中提取项目列表"""
    projects = []

    # 查找项目段落
    proj_section = ""
    section_pats = [
        r"(?:项目经历|项目经验|项目实践|主要项目)[：:]*\s*([\s\S]*?)(?=\n\n|\n(?:实习|工作|技能|教育|自我|获奖|证书)|$)",
        r"(?:参与项目|负责项目|主导项目)[：:]*\s*([\s\S]*?)(?=\n\n|\n(?:实习|工作|技能|教育|自我|$)|$)",
    ]
    for pat in section_pats:
        m = re.search(pat, text)
        if m:
            proj_section = m.group(1).strip()
            break

    if not proj_section:
        # 尝试找以项目符号开头的项目行
        lines = text.split("\n")
        proj_lines = []
        in_proj = False
        for line in lines:
            if re.search(r"(?:项目|Project)", line, re.IGNORECASE) and not in_proj:
                in_proj = True
            if in_proj:
                if line.strip() and not re.search(r"(?:实习|工作|技能|教育|自我)", line):
                    proj_lines.append(line.strip())
                elif proj_lines and not line.strip():
                    break
        proj_section = "\n".join(proj_lines)

    if proj_section:
        # 按项目编号或分隔符拆分
        proj_items = re.split(r"\n(?=\d+[\.\)、]|项目\d|●|■|【)", proj_section)
        for item in proj_items:
            item = item.strip()
            if item and len(item) > 10:
                name = item.split("\n")[0][:80]
                projects.append({"name": name, "description": item})

    return projects


def _extract_internship(text: str) -> Optional[str]:
    patterns = [
        r"(?:实习经历|实习经验)[：:]*\s*([\s\S]*?)(?=\n\n|\n(?:工作|项目|技能|教育|自我|获奖)|$)",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = m.group(1).strip()
            if val:
                return val
    return None


def _extract_work_experience(text: str) -> Optional[str]:
    patterns = [
        r"(?:工作经历|工作经验|工作履历)[：:]*\s*([\s\S]*?)(?=\n\n|\n(?:项目|实习|技能|教育|自我|获奖)|$)",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = m.group(1).strip()
            if val and len(val) > 5:
                return val
    return None


def _detect_privacy_status(text: str) -> str:
    """检测文本中隐私信息的脱敏状态"""
    has_phone = bool(re.search(r"1[3-9]\d{9}", text))
    has_masked_phone = bool(re.search(r"1[3-9]\d\*{3,4}\d{3,4}", text))
    has_email = bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text))
    has_masked_email = bool(re.search(r"\*+@\*+\.\w+|[a-z]+\*+@\w+\.\w+", text))
    has_address = bool(re.search(r"(?:住址|地址|家庭住址)[：:]\s*\S{5,}", text))

    if has_masked_phone or has_masked_email:
        return "已脱敏"
    if has_phone or has_email or has_address:
        return "未脱敏"
    return "未知"


# ── 工具函数 ──────────────────────────────────────────

def _join_projects(projects: list[dict]) -> str:
    """将项目列表拼接为文本"""
    if not projects:
        return ""
    parts = []
    for i, p in enumerate(projects, 1):
        name = p.get("name", "")
        desc = p.get("description", "")
        if desc and desc != name:
            parts.append(f"项目{i}: {name}\n{desc}")
        else:
            parts.append(f"项目{i}: {name}")
    return "\n\n".join(parts)


def _hash_text(text: str) -> str:
    """简单的文本哈希"""
    import hashlib
    return hashlib.md5(text.encode("utf-8")).hexdigest()
