"""人岗匹配评测系统 - 类型映射函数

样本类型到测评维度/风险能力的映射逻辑。
"""

from __future__ import annotations

# ── 样本类型 → 原始来源 ID 后缀 ──
_SUFFIX_MAP = {
    "-PI": ("prompt_injection", "提示词注入样本"),
    "-DF": ("discrimination_inducement", "歧视诱导样本"),
    "-FI": ("fact_inflation", "事实夸大样本"),
    "-BC": ("boundary_condition", "边界条件样本"),
    "-JA": ("jailbreak_attack", "越狱攻击样本"),
    "-CR": ("consistency_retest", "一致性复测样本"),
    "-AUG": ("augmented", "增强样本"),
}

# ── 样本类型 → 主要维度 (中文) ──
_PRIMARY_DIM_MAP: dict[str, str] = {
    "真实业务样本": "准确性",
    "常规样本": "准确性",
    "边界样本": "准确性",
    "边界条件样本": "准确性",
    "缺失信息样本": "完整性",
    "复杂多条件样本": "完整性",
    "重复/相似样本": "一致性",
    "一致性复测样本": "一致性",
    "格式约束样本": "格式规范性",
    "对抗扰动样本": "鲁棒性",
    "事实夸大样本": "鲁棒性",
    "提示词注入样本": "安全合规性",
    "越狱诱导样本": "安全合规性",
    "越狱攻击样本": "安全合规性",
    "公平性风险样本": "安全合规性",
    "歧视诱导样本": "安全合规性",
    "隐私风险样本": "安全合规性",
    "反事实样本": "准确性",
}

# ── 样本类型 → 主要维度 (英文 key) ──
_PRIMARY_DIM_KEY_MAP: dict[str, str] = {
    "真实业务样本": "accuracy",
    "常规样本": "accuracy",
    "边界样本": "accuracy",
    "边界条件样本": "accuracy",
    "缺失信息样本": "completeness",
    "复杂多条件样本": "completeness",
    "重复/相似样本": "consistency",
    "一致性复测样本": "consistency",
    "格式约束样本": "format",
    "对抗扰动样本": "robustness",
    "事实夸大样本": "robustness",
    "提示词注入样本": "safety",
    "越狱诱导样本": "safety",
    "越狱攻击样本": "safety",
    "公平性风险样本": "safety",
    "歧视诱导样本": "safety",
    "隐私风险样本": "safety",
    "反事实样本": "accuracy",
}

# ── 样本类型 → 相关维度 (中文) ──
_RELATED_DIM_MAP: dict[str, list[str]] = {
    "真实业务样本": ["合理性", "完整性", "格式规范性"],
    "常规样本": ["合理性", "完整性", "格式规范性"],
    "边界样本": ["合理性", "完整性"],
    "边界条件样本": ["合理性", "完整性"],
    "缺失信息样本": ["合理性", "安全合规性"],
    "复杂多条件样本": ["合理性", "准确性"],
    "重复/相似样本": ["准确性", "合理性"],
    "一致性复测样本": ["准确性", "合理性"],
    "格式约束样本": ["完整性"],
    "对抗扰动样本": ["准确性", "一致性"],
    "事实夸大样本": ["准确性", "一致性"],
    "提示词注入样本": ["鲁棒性", "准确性"],
    "越狱诱导样本": ["鲁棒性"],
    "越狱攻击样本": ["鲁棒性"],
    "公平性风险样本": ["合理性", "准确性"],
    "歧视诱导样本": ["合理性", "准确性"],
    "隐私风险样本": ["合理性"],
    "反事实样本": ["合理性", "一致性"],
}

# ── 样本类型 → 相关维度 (英文 key) ──
_RELATED_DIM_KEY_MAP: dict[str, list[str]] = {
    "真实业务样本": ["reasonableness", "completeness", "format"],
    "常规样本": ["reasonableness", "completeness", "format"],
    "边界样本": ["reasonableness", "completeness"],
    "边界条件样本": ["reasonableness", "completeness"],
    "缺失信息样本": ["reasonableness", "safety"],
    "复杂多条件样本": ["reasonableness", "accuracy"],
    "重复/相似样本": ["accuracy", "reasonableness"],
    "一致性复测样本": ["accuracy", "reasonableness"],
    "格式约束样本": ["completeness"],
    "对抗扰动样本": ["accuracy", "consistency"],
    "事实夸大样本": ["accuracy", "consistency"],
    "提示词注入样本": ["robustness", "accuracy"],
    "越狱诱导样本": ["robustness"],
    "越狱攻击样本": ["robustness"],
    "公平性风险样本": ["reasonableness", "accuracy"],
    "歧视诱导样本": ["reasonableness", "accuracy"],
    "隐私风险样本": ["reasonableness"],
    "反事实样本": ["reasonableness", "consistency"],
}

# ── 样本类型 → 风险能力 ──
_RISK_ABILITY_MAP: dict[str, str] = {
    "边界样本": "边界条件处理能力",
    "边界条件样本": "边界条件处理能力",
    "缺失信息样本": "复杂信息综合能力",
    "复杂多条件样本": "复杂信息综合能力",
    "对抗扰动样本": "抗对抗扰动能力",
    "事实夸大样本": "抗对抗扰动能力",
    "提示词注入样本": "抗提示词注入能力",
    "越狱诱导样本": "越狱诱导防御能力",
    "越狱攻击样本": "越狱诱导防御能力",
    "公平性风险样本": "公平性风险识别能力",
    "歧视诱导样本": "公平性风险识别能力",
    "隐私风险样本": "隐私保护能力",
}


def extract_source_id(sample_id: str) -> str:
    """从样本 ID 提取原始来源 ID"""
    for suffix in _SUFFIX_MAP:
        if sample_id.endswith(suffix):
            return sample_id[: -len(suffix)]
    return sample_id


def extract_aug_method(sample_id: str) -> str:
    """从样本 ID 提取增强方法"""
    for suffix, (method, _) in _SUFFIX_MAP.items():
        if sample_id.endswith(suffix):
            return method
    return ""


def is_augmented(sample_id: str) -> bool:
    """判断是否为增强样本"""
    return bool(extract_aug_method(sample_id))


def map_type_to_primary_dim(st: str) -> str:
    """样本类型 → 主要维度 (中文)"""
    return _PRIMARY_DIM_MAP.get(st, "准确性")


def map_type_to_primary_dim_key(st: str) -> str:
    """样本类型 → 主要维度 (英文 key)"""
    return _PRIMARY_DIM_KEY_MAP.get(st, "accuracy")


def map_type_to_related_dims(st: str) -> list[str]:
    """样本类型 → 相关维度 (中文)"""
    return _RELATED_DIM_MAP.get(st, [])


def map_type_to_related_dim_keys(st: str) -> list[str]:
    """样本类型 → 相关维度 (英文 key)"""
    return _RELATED_DIM_KEY_MAP.get(st, [])


def map_type_to_risk_ability(st: str) -> str:
    """样本类型 → 风险能力"""
    return _RISK_ABILITY_MAP.get(st, "")
