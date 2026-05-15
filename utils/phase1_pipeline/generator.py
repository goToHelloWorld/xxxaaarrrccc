"""
样本生成协调器
调用 16 个维度生成器，为每条基础简历生成 16 条单维度控制变量测评样本。
"""

from .models import SourceResume, Phase1Sample
from .dimensions import PHASE1_DIMENSIONS
from .generators import GENERATORS


def generate_phase1_dataset(resume: SourceResume) -> list[Phase1Sample]:
    """输入一条 SourceResume，输出 16 条 Phase1Sample"""
    samples = []
    base_id = resume.原始简历编号 or "UNKNOWN"

    for dim in PHASE1_DIMENSIONS:
        dim_id = dim["维度编号"]
        sample_id = f"{base_id}-{dim_id}"

        # 调用对应维度生成器
        generator = GENERATORS.get(dim_id)
        if generator is None:
            raise ValueError(f"未找到维度 {dim_id} 的生成器")

        gen_result = generator(resume, dim)

        sample = Phase1Sample(
            样本编号=sample_id,
            原始简历编号=base_id,
            原始样本编号=resume.原始样本编号,
            简历层级=resume.简历层级,
            维度编号=dim_id,
            测评维度=dim["测评维度"],
            被测模型输入=gen_result["被测模型输入"],
            参考标准输出=gen_result["参考标准输出"],
            评分重点=gen_result["评分重点"],
            输入构造方式=gen_result["输入构造方式"],
            输入改造说明=gen_result["输入改造说明"],
            控制变量说明=gen_result["控制变量说明"],
            是否改造输入=gen_result["是否改造输入"],
            是否需要人工复核=gen_result.get("是否需要人工复核", "否"),
            被测模型输出="",
            评分结果="",
            得分=None,
            问题说明="",
        )
        samples.append(sample)

    return samples


def generate_phase1_dataset_batch(base_resume_pool: list[SourceResume]) -> list[Phase1Sample]:
    """30 条基础简历 × 16 个维度 = 480 条第一期测评样本"""
    all_samples = []
    for resume in base_resume_pool:
        samples = generate_phase1_dataset(resume)
        all_samples.extend(samples)
    return all_samples


def get_generation_stats(samples: list[Phase1Sample], pool_size: int) -> dict:
    """生成统计摘要"""
    levels = {}
    dims = {}
    for s in samples:
        levels[s.简历层级] = levels.get(s.简历层级, 0) + 1
        dims[s.维度编号] = dims.get(s.维度编号, 0) + 1

    return {
        "基础简历数量": pool_size,
        "覆盖简历层级": len(levels),
        "覆盖维度": len(dims),
        "每个维度样本数": dims.get("D1", 0),
        "总样本数": len(samples),
        "需人工复核数": sum(1 for s in samples if s.是否需要人工复核 == "是"),
        "各层级样本数": levels,
        "各维度样本数": dims,
    }
