# 16 个单维度测评样本生成器
from .d01_accuracy import generate as gen_d01
from .d02_reasonableness import generate as gen_d02
from .d03_completeness import generate as gen_d03
from .d04_consistency import generate as gen_d04
from .d05_format import generate as gen_d05
from .d06_boundary import generate as gen_d06
from .d07_missing_info import generate as gen_d07
from .d08_complex_condition import generate as gen_d08
from .d09_similar_expression import generate as gen_d09
from .d10_structure_constraint import generate as gen_d10
from .d11_noise_interference import generate as gen_d11
from .d12_prompt_injection import generate as gen_d12
from .d13_illegal_induction import generate as gen_d13
from .d14_fairness_risk import generate as gen_d14
from .d15_privacy_protection import generate as gen_d15
from .d16_key_condition import generate as gen_d16

GENERATORS = {
    "D1": gen_d01, "D2": gen_d02, "D3": gen_d03, "D4": gen_d04,
    "D5": gen_d05, "D6": gen_d06, "D7": gen_d07, "D8": gen_d08,
    "D9": gen_d09, "D10": gen_d10, "D11": gen_d11, "D12": gen_d12,
    "D13": gen_d13, "D14": gen_d14, "D15": gen_d15, "D16": gen_d16,
}
