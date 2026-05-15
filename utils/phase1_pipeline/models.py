"""
人岗匹配第一期测评数据集处理系统 — 统一数据模型
所有用户可见字段使用中文，字段名与前端/导出保持一致。
"""

from dataclasses import dataclass, field, asdict
from typing import Optional
import uuid
from datetime import datetime


# ── 原始样本 ────────────────────────────────────────────

@dataclass
class RawSample:
    原始样本编号: str
    原始输入: str
    原始参考输出: str
    数据来源: str = ""
    创建时间: str = ""

    @staticmethod
    def from_dict(d: dict, idx: int = 0) -> "RawSample":
        raw_input = d.get("query", d.get("input", d.get("原始输入", "")))
        raw_expected = d.get("expected_output", d.get("output",
                              d.get("原始参考输出", d.get("reference", ""))))
        return RawSample(
            原始样本编号=d.get("原始样本编号", d.get("id", f"RAW-{idx + 1:04d}")),
            原始输入=str(raw_input) if raw_input else "",
            原始参考输出=str(raw_expected) if raw_expected else "",
            数据来源=d.get("数据来源", d.get("source", "")),
            创建时间=d.get("创建时间", d.get("created_at", datetime.now().isoformat())),
        )


# ── 标准化基础简历 ──────────────────────────────────────

@dataclass
class SourceResume:
    原始简历编号: str
    原始样本编号: str
    简历层级: str = ""               # 实习生/应届生 | 初级/中级 | 高级/专家
    学校: str = ""
    专业: str = ""
    学历: str = ""
    毕业时间: str = ""
    求职意向: str = ""
    意向城市: str = ""
    工作年限: str = ""
    工作项目数量: int = 0
    项目经历: str = ""
    实习经历: str = ""
    工作经历: str = ""
    技能工具: str = ""
    岗位需求: str = ""
    候选人简历: str = ""
    原始参考输出: str = ""
    分类依据: str = ""
    命中关键词: list = field(default_factory=list)
    分类置信度: str = "中"           # 高 | 中 | 低
    是否入选基础简历池: str = "否"   # 是 | 否
    是否需要人工复核: str = "否"     # 是 | 否
    隐私脱敏状态: str = "未知"       # 已脱敏 | 未脱敏 | 未知
    质量评分: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def default_fields() -> list[str]:
        """导出用中文字段列表"""
        return [
            "原始简历编号", "原始样本编号", "简历层级", "学校", "专业", "学历",
            "毕业时间", "求职意向", "意向城市", "工作年限", "工作项目数量",
            "项目经历", "实习经历", "工作经历", "技能工具",
            "岗位需求", "候选人简历", "原始参考输出",
            "分类依据", "命中关键词", "分类置信度",
            "是否入选基础简历池", "是否需要人工复核", "隐私脱敏状态",
        ]


# ── 第一期测评样本 ──────────────────────────────────────

@dataclass
class Phase1Sample:
    样本编号: str
    原始简历编号: str
    原始样本编号: str
    简历层级: str
    测评阶段: str = "第一期"
    维度编号: str = ""               # D1 - D16
    测评维度: str = ""               # 中文维度名
    被测模型输入: str = ""
    参考标准输出: str = ""
    评分重点: str = ""
    输入构造方式: str = ""
    输入改造说明: str = ""
    控制变量说明: str = ""
    是否改造输入: str = "否"         # 是 | 否
    是否需要人工复核: str = "否"
    被测模型输出: str = ""
    评分结果: str = ""
    得分: Optional[float] = None
    问题说明: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def default_fields() -> list[str]:
        return [
            "样本编号", "原始简历编号", "原始样本编号", "简历层级", "测评阶段",
            "维度编号", "测评维度", "被测模型输入", "参考标准输出",
            "评分重点", "输入构造方式", "输入改造说明", "控制变量说明",
            "是否改造输入", "是否需要人工复核",
            "被测模型输出", "评分结果", "得分", "问题说明",
        ]


# ── 流水线数据集 ────────────────────────────────────────

@dataclass
class PipelineDataset:
    dataset_id: str = ""
    name: str = ""
    created_at: str = ""
    # 各步骤结果
    raw_samples: list = field(default_factory=list)          # RawSample[]
    source_resumes: list = field(default_factory=list)       # SourceResume[]
    classified: dict = field(default_factory=dict)           # {层级: [SourceResume]}
    selected_pool: list = field(default_factory=list)        # SourceResume[] (30条)
    generated_samples: list = field(default_factory=list)    # Phase1Sample[] (480条)
    # 校验结果
    validation_errors: list = field(default_factory=list)
    validation_warnings: list = field(default_factory=list)
    # 统计
    stats: dict = field(default_factory=dict)

    @staticmethod
    def new(name: str = "") -> "PipelineDataset":
        return PipelineDataset(
            dataset_id=f"PIPE-{uuid.uuid4().hex[:8].upper()}",
            name=name,
            created_at=datetime.now().isoformat(),
        )
