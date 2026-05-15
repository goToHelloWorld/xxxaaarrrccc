"""评测管理相关 API 路由"""

from __future__ import annotations

import io
import json
import random
import statistics as _stats
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Query, UploadFile
from fastapi.responses import StreamingResponse

from config import (
    DEFAULT_QUOTAS,
    DIM16_DESCRIPTIONS,
    DIM16_KEYS,
    DIM16_LABELS,
    DIM_KEYS_7,
    DIM_LABELS_7,
    DIM_THRESHOLDS,
    EMPTY_SUMMARY,
    HIGH_RISK_SAMPLE_TYPES,
    PHASE_DATASETS,
    SAMPLE_TYPE_CONFIGS,
    SCORING_RULES,
    SEVEN_DIM_KEYS,
    SEVEN_DIM_LABELS,
)
from mapping import (
    extract_aug_method,
    extract_source_id,
    is_augmented,
    map_type_to_primary_dim,
    map_type_to_primary_dim_key,
    map_type_to_risk_ability,
    map_type_to_related_dim_keys,
    map_type_to_related_dims,
)
from tools.jsonl_utils import read_jsonl
from utils.dimension_mapping import (
    _extract_raw_scores,
    aggregate_dims_from_results,
    build_dimension_summary,
    empty_dimension_summary,
)
from utils.response import error_response, success_response
from utils.shared import (
    evaluator,
    get_current_task_dataset,
    get_dataset_lock,
    get_generated_datasets,
    get_imported_dataset,
    get_imported_dataset_lock,
    get_phase1_datasets,
    get_phase1_lock,
    get_tested_model_client,
    get_tested_model_config,
)

router = APIRouter(prefix="/api", tags=["evaluation"])

BASE_DIR = Path(__file__).resolve().parent.parent


# ── 基础评测 API ──

@router.post("/generate")
def api_generate(payload: dict):
    """调用真实模型生成被测输出"""
    sample = payload.get("sample", payload)
    try:
        output = evaluator.generate_model_output(sample)
        return success_response(data={"model_output": output})
    except Exception as e:
        return error_response(message=f"生成失败: {e}", code=500)


@router.post("/evaluate")
def api_evaluate(sample: dict):
    """单样本评测"""
    if not str(sample.get("model_output", "")).strip():
        try:
            sample["model_output"] = evaluator.generate_model_output(sample)
        except Exception as e:
            return error_response(message=f"自动生成 model_output 失败: {e}", code=500)
    try:
        result = evaluator.evaluate(sample)
        return success_response(data=result)
    except Exception as e:
        return error_response(message=str(e), code=500)


@router.post("/evaluate/batch")
def api_evaluate_batch(payload: dict):
    """批量评测（前端传入样本列表）"""
    samples = payload.get("samples", [])
    results: list[dict[str, Any]] = []
    failed = 0

    for s in samples:
        if not str(s.get("model_output", "")).strip():
            try:
                s["model_output"] = evaluator.generate_model_output(s)
            except Exception:
                results.append({"error": "生成失败", "sample_id": s.get("id", "")})
                failed += 1
                continue
        try:
            results.append(evaluator.evaluate(s))
        except Exception as e:
            results.append({"error": str(e), "sample_id": s.get("id", "")})
            failed += 1

    return success_response(
        data={"results": results, "total": len(results)},
        total=len(results),
        failed=failed,
        succeeded=len(results) - failed,
    )


# ── 评测结果查询 ──

@router.get("/eval-results/{phase}")
def api_get_eval_results(phase: int, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200)):
    """获取已评测结果列表"""
    results_path = BASE_DIR / "data" / "jsonl" / "job_match_eval_results.jsonl"
    if not results_path.exists():
        return success_response(data=[], total=0, page=1, total_pages=0)

    all_results = read_jsonl(results_path)
    total = len(all_results)
    total_pages = max(1, (total + page_size - 1) // page_size)
    start = (page - 1) * page_size
    end = start + page_size

    return success_response(
        data={"results": all_results[start:end], "total": total},
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


# ── 汇总统计 ──

@router.get("/summary/phase/{phase}")
def api_phase_summary(phase: int):
    """返回指定阶段的汇总统计（业务 7 维映射）"""
    results_path = BASE_DIR / "data" / "jsonl" / "job_match_eval_results.jsonl"
    if not results_path.exists():
        return success_response(data=EMPTY_SUMMARY)

    all_results = read_jsonl(results_path)
    if not all_results:
        return success_response(data=EMPTY_SUMMARY)

    overall_scores: list[float] = []
    conclusions: dict[str, int] = {}
    risk_levels: dict[str, int] = {}

    dim_stats = aggregate_dims_from_results(all_results, SEVEN_DIM_KEYS, SEVEN_DIM_LABELS)

    for r in all_results:
        scores = r.get("scores", r.get("result", r))
        overall = scores.get("overall_score", 0)
        if isinstance(overall, dict):
            overall = overall.get("overall_score", overall.get("score", 0))
        try:
            overall_scores.append(float(overall))
        except (TypeError, ValueError):
            overall_scores.append(0.0)

        scores = r.get("scores", r.get("result", r))
        conclusion = scores.get("conclusion", "")
        if isinstance(conclusion, dict):
            conclusion = conclusion.get("result", conclusion.get("label", str(conclusion)))
        conclusions[str(conclusion)] = conclusions.get(str(conclusion), 0) + 1

        risk = scores.get("risk_level", scores.get("risk", ""))
        if isinstance(risk, dict):
            risk = risk.get("level", risk.get("label", str(risk)))
        risk_levels[str(risk)] = risk_levels.get(str(risk), 0) + 1

    n = len(overall_scores)
    pass_count = sum(1 for v in overall_scores if v >= 60)
    overview = {
        "total_samples": n,
        "overall_mean": round(_stats.mean(overall_scores), 1) if overall_scores else 0,
        "overall_median": round(_stats.median(overall_scores), 1) if overall_scores else 0,
        "overall_stdev": round(_stats.stdev(overall_scores), 1) if n > 1 else 0,
        "pass_rate": round(pass_count / n * 100, 1) if n > 0 else 0,
        "pass_count": pass_count,
        "conclusions": conclusions,
        "risk_levels": risk_levels,
    }

    return success_response(data={"overview": overview, "dimensions": dim_stats})


@router.get("/evaluation/phase1/dimension-summary")
def api_dimension_summary():
    """获取维度评分汇总（技术 7 维映射）"""
    results_path = BASE_DIR / "data" / "jsonl" / "job_match_eval_results.jsonl"
    if not results_path.exists():
        return success_response(data={
            "dimension_summary": empty_dimension_summary(),
            "sample_type_dimension_summary": {},
            "risk_ability_summary": {},
        })

    all_results = read_jsonl(results_path)
    if not all_results:
        return success_response(data={
            "dimension_summary": empty_dimension_summary(),
            "sample_type_dimension_summary": {},
            "risk_ability_summary": {},
        })

    dim_summary = build_dimension_summary(all_results, DIM_KEYS_7, DIM_LABELS_7)
    return success_response(
        data={
            "dimension_summary": dim_summary,
            "sample_type_dimension_summary": {},
            "risk_ability_summary": {},
        }
    )


# ── 维度矩阵 ──

@router.get("/evaluation/sample-dimension-matrix")
def api_sample_dimension_matrix():
    """获取样本类型与测评维度矩阵"""
    all_dim_keys = DIM16_KEYS
    dim_labels = DIM16_LABELS

    rows = []
    for cfg in SAMPLE_TYPE_CONFIGS:
        row = {
            "id": cfg["id"],
            "name": cfg["name"],
            "description": cfg["description"],
            "riskAbilities": cfg["riskAbilities"],
            "scoringFocus": cfg.get("scoringFocus", ""),
            "failureCases": cfg.get("failureCases", ""),
            "example": cfg.get("example", ""),
            "dimensions": {},
        }
        for dk in all_dim_keys:
            if dk in cfg["primaryDimensions"]:
                row["dimensions"][dk] = "primary"
            elif dk in cfg["relatedDimensions"]:
                row["dimensions"][dk] = "related"
            else:
                row["dimensions"][dk] = "none"
        rows.append(row)

    return success_response(
        data={
            "dimensions": [{"key": dk, "name": dl, "description": DIM16_DESCRIPTIONS.get(dk, "")}
                           for dk, dl in zip(all_dim_keys, dim_labels)],
            "sampleTypes": rows,
        }
    )


# ── 数据集生成与管理 ──

@router.post("/evaluation/dataset/generate")
def api_dataset_generate(payload: dict):
    """生成标准测评集"""
    target_count = payload.get("targetCount", 120)
    max_per_source = payload.get("maxSamplesPerSource", 2)
    enabled_types = payload.get("enabledSampleTypes", [])
    include_aug = payload.get("includeAugmentedSamples", True)
    include_risk = payload.get("includeRiskSamples", True)

    phase_cfg = PHASE_DATASETS.get(1)
    candidates: list[dict] = []
    for fname in phase_cfg.get("files", []):
        fp = BASE_DIR / fname
        if fp.exists():
            for row in read_jsonl(fp):
                candidates.append(row)

    if not candidates:
        return error_response(message="候选样本池为空", code=500)

    pool = candidates
    if enabled_types:
        pool = [s for s in pool if s.get("sample_type") in enabled_types]
    if not include_aug:
        pool = [s for s in pool if "-" not in s.get("id", "")]
    if not include_risk:
        pool = [s for s in pool if s.get("sample_type") not in HIGH_RISK_SAMPLE_TYPES]

    if not pool:
        return error_response(message="筛选后无可用样本", code=500)

    groups = defaultdict(list)
    for s in pool:
        groups[s.get("sample_type", "其他")].append(s)

    quotas = DEFAULT_QUOTAS
    selected: list[dict] = []
    source_count: dict[str, int] = Counter()

    def pick(s: dict) -> None:
        src_id = extract_source_id(s.get("id", ""))
        source_count[src_id] += 1
        selected.append(s)

    def can_pick(s: dict, limit: int) -> bool:
        src_id = extract_source_id(s.get("id", ""))
        return source_count.get(src_id, 0) < limit

    for type_name, quota in quotas.items():
        group = groups.get(type_name, [])
        random.shuffle(group)
        picked = 0
        for s in group:
            if picked >= quota:
                break
            if not can_pick(s, max_per_source):
                continue
            pick(s)
            picked += 1
        if picked < quota:
            relax = max_per_source + 1
            for s in group:
                if picked >= quota:
                    break
                if s in selected:
                    continue
                if not can_pick(s, relax):
                    continue
                pick(s)
                picked += 1

    if len(selected) < target_count:
        remaining = [s for s in pool if s not in selected]
        random.shuffle(remaining)
        for s in remaining:
            if len(selected) >= target_count:
                break
            if not can_pick(s, max_per_source + 2):
                continue
            pick(s)

    shortfall = max(0, target_count - len(selected))

    now = datetime.now()
    dataset_id = f"DATASET-{now.strftime('%Y%m%d')}-{random.randint(1, 999):03d}"
    eval_index = 0
    output_samples: list[dict[str, Any]] = []

    for s in selected[:target_count]:
        eval_index += 1
        st = s.get("sample_type", "")
        output_samples.append({
            "eval_sample_id": f"EVAL-{eval_index:06d}",
            "candidate_sample_id": s.get("id", ""),
            "source_sample_id": extract_source_id(s.get("id", "")),
            "scenario": s.get("primary_scene", "人岗匹配"),
            "sub_scenario": s.get("sub_scene", ""),
            "sample_type": st,
            "primary_dimension": map_type_to_primary_dim(st),
            "primary_dimension_key": map_type_to_primary_dim_key(st),
            "related_dimensions": map_type_to_related_dims(st),
            "related_dimension_keys": map_type_to_related_dim_keys(st),
            "risk_ability": map_type_to_risk_ability(st),
            "query": s.get("model_input", ""),
            "expected_output": s.get("gold_label", ""),
            "scoring_rule": SCORING_RULES.get(st, SCORING_RULES.get("常规样本", "")),
            "generation_method": "从候选样本池抽样",
            "augmentation_method": extract_aug_method(s.get("id", "")),
            "is_augmented": is_augmented(s.get("id", "")),
            "is_high_risk": st in HIGH_RISK_SAMPLE_TYPES,
            "source_query": s.get("model_input", ""),
            "source_expected_output": s.get("gold_label", ""),
            "dataset_version": "v1.0",
            "status": "待评测",
            "review_status": "已通过",
            "created_at": now.isoformat(),
        })

    unique_sources = len(set(extract_source_id(s.get("id", "")) for s in selected[:target_count]))
    max_src = max(source_count.values()) if source_count else 0

    result = {
        "datasetId": dataset_id,
        "version": "v1.0",
        "total": len(output_samples),
        "uniqueSourceCount": unique_sources,
        "maxSamplesPerSource": max_src,
        "duplicatedSourceCount": sum(1 for v in source_count.values() if v > 1),
        "dimensionDistribution": {},
        "sampleTypeDistribution": {},
        "riskAbilityDistribution": {},
        "augmentedCount": sum(1 for s in output_samples if s["is_augmented"]),
        "originalLikeCount": sum(1 for s in output_samples if not s["is_augmented"]),
        "reviewPendingCount": 0,
        "highRiskCount": sum(1 for s in output_samples if s["is_high_risk"]),
        "isValid": len(output_samples) >= 100,
        "validationMessages": [],
        "shortfall": shortfall,
        "targetCount": target_count,
        "samples": output_samples,
    }

    _generated_datasets = get_generated_datasets()
    _lock = get_dataset_lock()
    with _lock:
        _generated_datasets[dataset_id] = result
    return success_response(data=result)


@router.post("/evaluation/dataset/save")
def api_dataset_save(payload: dict):
    """保存标准测评集"""
    dataset_id = payload.get("datasetId", "")
    version = payload.get("version", "v1.0")
    name = payload.get("name", f"测评集 {dataset_id}")
    samples = payload.get("samples", [])

    _generated_datasets = get_generated_datasets()
    _lock = get_dataset_lock()

    with _lock:
        ds = _generated_datasets.get(dataset_id, {})
        if not ds:
            return error_response(message="数据集不存在", code=404)

        ds["name"] = name
        ds["version"] = version
        ds["savedAt"] = datetime.now().isoformat()

    out_path = BASE_DIR / "data" / "jsonl" / f"generated_dataset_{dataset_id}.jsonl"
    from tools.jsonl_utils import write_jsonl
    write_jsonl(out_path, samples or ds.get("samples", []))

    return success_response(data={"datasetId": dataset_id, "path": str(out_path)})


@router.post("/evaluation/task/use-dataset")
def api_task_use_dataset(payload: dict):
    """确认加入当前测评任务"""
    phase = payload.get("phase", "phase1")
    dataset_id = payload.get("datasetId", "")

    _generated_datasets = get_generated_datasets()
    _current_task_dataset = get_current_task_dataset()
    _lock = get_dataset_lock()

    with _lock:
        ds = _generated_datasets.get(dataset_id, {})
        if not ds:
            return error_response(message="数据集不存在", code=404)

        _current_task_dataset[phase] = {
            "datasetId": dataset_id,
            "samples": ds.get("samples", []),
            "appliedAt": datetime.now().isoformat(),
        }
    return success_response(
        data={"phase": phase, "datasetId": dataset_id, "sampleCount": len(ds.get("samples", []))}
    )


@router.get("/evaluation/dataset/export")
def api_dataset_export(datasetId: str = "", type: str = "csv"):
    """导出生成的测评集"""
    _generated_datasets = get_generated_datasets()

    ds = _generated_datasets.get(datasetId, {})
    if not ds:
        return error_response(message="数据集不存在", code=404)

    samples = ds.get("samples", [])
    if type == "json":
        return success_response(data=samples)

    buf = io.StringIO()
    buf.write('\ufeff')
    if samples:
        fieldnames = list(samples[0].keys())
        import csv as _csv
        writer = _csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(samples)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=dataset_{datasetId}.csv"},
    )


# ════════════════════════════════════════════════════════════════
#  Phase1 单维度控制变量测评数据集 API
#  /api/evaluation/phase1/single-dimension-dataset
# ════════════════════════════════════════════════════════════════

EXCEL_PATH = BASE_DIR / "data" / "人岗匹配模型第一期单维度测评数据集_16条.xlsx"

PHASE1_EXPORT_FIELDS = [
    "序号", "样本编号", "来源简历编号", "主测维度编号", "主测维度",
    "被测模型输入", "参考标准输出", "控制变量说明", "输入改造说明",
    "构造方式", "评分重点", "合格标准", "预期风险点",
    "对照样本编号", "是否改造输入",
    "被测模型输出", "评分结果", "得分", "问题说明",
]


def _parse_phase1_excel(filepath: str | Path) -> list[dict]:
    """解析 Phase1 Excel 中的「一期数据集」sheet"""
    try:
        import openpyxl
    except ImportError:
        raise RuntimeError("缺少 openpyxl 依赖，请执行: pip install openpyxl")

    wb = openpyxl.load_workbook(str(filepath))
    try:
        if "一期数据集" not in wb.sheetnames:
            raise RuntimeError("Excel 中未找到「一期数据集」工作表")

        ws = wb["一期数据集"]
        headers = [str(c.value) if c.value is not None else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]

        samples: list[dict] = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            sample: dict[str, str] = {}
            for i, v in enumerate(row):
                key = headers[i] if i < len(headers) else f"col_{i}"
                sample[key] = str(v).strip() if v is not None else ""
            sample.setdefault("被测模型输出", "")
            sample.setdefault("评分结果", "")
            sample.setdefault("得分", "")
            sample.setdefault("问题说明", "")
            sample.setdefault("是否需要人工复核", "")
            sample.setdefault("测评阶段", "第一期")
            samples.append(sample)
    finally:
        wb.close()
    return samples


# ── 1. 导入数据集 ──

@router.post("/evaluation/phase1/single-dimension-dataset/import")
def api_phase1_single_dim_import(payload: dict):
    """导入第一期单维度控制变量测评数据集

    传入 filePath 指定 Excel 文件路径，不传则使用默认路径。
    """
    file_path_str = payload.get("filePath", "")
    dataset_name = payload.get("name", "第一期单维度控制变量测评集")
    if file_path_str:
        src_path = (BASE_DIR / file_path_str).resolve()
        if not src_path.is_relative_to(BASE_DIR):
            return error_response(message="文件路径不允许超出项目目录", code=403)
    else:
        src_path = EXCEL_PATH

    if not src_path.exists():
        return error_response(message=f"文件不存在: {src_path}", code=404)

    try:
        samples = _parse_phase1_excel(src_path)
    except RuntimeError as e:
        return error_response(message=str(e), code=500)
    except Exception as e:
        return error_response(message=f"解析 Excel 失败: {e}", code=500)

    if not samples:
        return error_response(message="「一期数据集」工作表中没有数据", code=500)

    dataset_id = "phase1-single-dim"

    # 维度覆盖
    dim_cover: dict[str, dict] = {}
    for s in samples:
        dk = s.get("主测维度编号", "")
        dn = s.get("主测维度", "")
        if dk:
            dim_cover[dk] = {"id": dk, "name": dn, "count": dim_cover.get(dk, {}).get("count", 0) + 1}

    dataset = {
        "datasetId": dataset_id,
        "name": dataset_name,
        "total": len(samples),
        "dimensionCount": len(dim_cover),
        "dimensionCoverage": list(dim_cover.values()),
        "importedAt": datetime.now().isoformat(),
        "sourceFile": str(src_path),
        "samples": samples,
    }

    _phase1_datasets = get_phase1_datasets()
    _phase1_lock = get_phase1_lock()
    with _phase1_lock:
        _phase1_datasets[dataset_id] = dataset

    return success_response(data={
        "datasetId": dataset_id,
        "name": dataset_name,
        "total": len(samples),
        "dimensionCount": len(dim_cover),
        "dimensionCoverage": list(dim_cover.values()),
        "importedAt": dataset["importedAt"],
        "samples": samples,
    })


# ── 2. 获取数据集 ──

@router.get("/evaluation/phase1/single-dimension-dataset")
def api_phase1_single_dim_get():
    """获取 Phase1 单维度数据集（从内存读取）"""
    _phase1_datasets = get_phase1_datasets()
    ds = _phase1_datasets.get("phase1-single-dim")
    if not ds:
        return success_response(data=None, message="尚未导入数据集")
    return success_response(data={
        "datasetId": ds.get("datasetId"),
        "name": ds.get("name"),
        "total": ds.get("total"),
        "dimensionCount": ds.get("dimensionCount"),
        "dimensionCoverage": ds.get("dimensionCoverage"),
        "importedAt": ds.get("importedAt"),
        "sourceFile": ds.get("sourceFile"),
        "samples": ds.get("samples", []),
    })


# ── 3. 获取样本详情 ──

@router.get("/evaluation/phase1/single-dimension-dataset/samples/{sampleId}")
def api_phase1_single_dim_sample(sampleId: str):
    """获取单条样本详情"""
    _phase1_datasets = get_phase1_datasets()
    ds = _phase1_datasets.get("phase1-single-dim", {})
    for s in ds.get("samples", []):
        if s.get("样本编号", "") == sampleId:
            return success_response(data={"sample": s, "datasetId": ds.get("datasetId")})
    return error_response(message=f"样本不存在: {sampleId}", code=404)


# ── 4. 更新模型输出 ──

@router.post("/evaluation/phase1/single-dimension-dataset/samples/{sampleId}/model-output")
def api_phase1_single_dim_model_output(sampleId: str, payload: dict):
    """更新或生成样本的模型输出

    mode=manual (默认): 直接传入被测模型输出内容
    mode=generate: 调用真实模型生成
    """
    mode = payload.get("mode", "manual")
    model_output = payload.get("modelOutput", "")

    _phase1_datasets = get_phase1_datasets()
    _phase1_lock = get_phase1_lock()

    with _phase1_lock:
        ds = _phase1_datasets.get("phase1-single-dim", {})
        sample = None
        for s in ds.get("samples", []):
            if s.get("样本编号", "") == sampleId:
                sample = s
                break

        if not sample:
            return error_response(message=f"样本不存在: {sampleId}", code=404)

        if mode == "generate":
            try:
                gen_input = {"model_input": sample.get("被测模型输入", ""), "id": sampleId}
                model_output = evaluator.generate_model_output(gen_input)
            except Exception as e:
                return error_response(message=f"模型生成失败: {e}", code=500)
        elif not model_output.strip():
            return error_response(message="请提供 modelOutput 或设置 mode=generate", code=400)

        sample["被测模型输出"] = model_output

    return success_response(data={
        "sampleId": sampleId,
        "modelOutput": model_output,
        "mode": mode,
    })


# ── 5. 更新评分结果 ──

@router.post("/evaluation/phase1/single-dimension-dataset/samples/{sampleId}/score")
def api_phase1_single_dim_score(sampleId: str, payload: dict):
    """更新样本的评分结果（人工评分或自动评测）

    人工评分: 传入 scoreResult / scoreValue / scoreNote
    自动评测 (mode=evaluate): 调用评测模型
    """
    mode = payload.get("mode", "manual")

    _phase1_datasets = get_phase1_datasets()
    _phase1_lock = get_phase1_lock()

    with _phase1_lock:
        ds = _phase1_datasets.get("phase1-single-dim", {})
        sample = None
        for s in ds.get("samples", []):
            if s.get("样本编号", "") == sampleId:
                sample = s
                break

        if not sample:
            return error_response(message=f"样本不存在: {sampleId}", code=404)

        if mode == "evaluate":
            # 自动评测模式
            if not sample.get("被测模型输出", "").strip():
                return error_response(message="请先生成或填写「被测模型输出」", code=400)
            try:
                eval_input = {
                    "id": sampleId, "sample_id": sampleId,
                    "model_input": sample.get("被测模型输入", ""),
                    "model_output": sample.get("被测模型输出", ""),
                    "expected_output": sample.get("参考标准输出", ""),
                    "scoring_rule": sample.get("评分重点", ""),
                    "primary_scene": "人岗匹配",
                    "sub_scene": f"单维度:{sample.get('主测维度', '')}",
                }
                result = evaluator.evaluate(eval_input)
                sample["评分结果"] = str(result.get("conclusion", result.get("scores", {}).get("conclusion", "")))
                sample["得分"] = str(result.get("overall_score", result.get("scores", {}).get("overall_score", "")))
                sample["问题说明"] = str(result.get("suggestion", ""))
            except Exception as e:
                return error_response(message=str(e), code=500)
        else:
            # 人工评分
            if "scoreResult" in payload:
                sample["评分结果"] = str(payload["scoreResult"])
            if "scoreValue" in payload:
                sample["得分"] = str(payload["scoreValue"])
            if "scoreNote" in payload:
                sample["问题说明"] = str(payload["scoreNote"])
            if "modelOutput" in payload and payload["modelOutput"]:
                sample["被测模型输出"] = str(payload["modelOutput"])

    return success_response(data={
        "sampleId": sampleId,
        "评分结果": sample.get("评分结果", ""),
        "得分": sample.get("得分", ""),
        "问题说明": sample.get("问题说明", ""),
    })


# ── 6. 导出 ──

@router.get("/evaluation/phase1/single-dimension-dataset/export")
def api_phase1_single_dim_export(type: str = Query("json")):
    """导出 Phase1 数据集

    type=json: JSON
    type=csv:  CSV 下载
    type=xlsx: XLSX 下载
    """
    _phase1_datasets = get_phase1_datasets()
    ds = _phase1_datasets.get("phase1-single-dim")
    if not ds:
        return error_response(message="尚未导入数据集", code=404)

    samples = ds.get("samples", [])

    if type == "json":
        return success_response(data={
            "datasetId": ds.get("datasetId"),
            "name": ds.get("name"),
            "total": len(samples),
            "dimensionCoverage": ds.get("dimensionCoverage"),
            "samples": samples,
        })

    if type == "csv":
        buf = io.StringIO()
        buf.write('﻿')
        import csv as _csv
        writer = _csv.DictWriter(buf, fieldnames=PHASE1_EXPORT_FIELDS, extrasaction='ignore')
        writer.writeheader()
        for s in samples:
            writer.writerow({f: s.get(f, "") for f in PHASE1_EXPORT_FIELDS})
        buf.seek(0)
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=phase1_single_dim_dataset.csv"},
        )

    if type == "xlsx":
        try:
            import openpyxl
        except ImportError:
            return error_response(message="缺少 openpyxl 依赖", code=500)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "一期数据集"

        # 表头
        for ci, f in enumerate(PHASE1_EXPORT_FIELDS, 1):
            ws.cell(row=1, column=ci, value=f)

        # 数据
        for ri, s in enumerate(samples, 2):
            for ci, f in enumerate(PHASE1_EXPORT_FIELDS, 1):
                ws.cell(row=ri, column=ci, value=s.get(f, ""))

        # 样式
        from openpyxl.styles import Font, PatternFill, Alignment
        hdr_font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
        hdr_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        for ci in range(1, len(PHASE1_EXPORT_FIELDS) + 1):
            cell = ws.cell(row=1, column=ci)
            cell.font = hdr_font
            cell.fill = hdr_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # 列宽
        for ci in range(1, len(PHASE1_EXPORT_FIELDS) + 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = 18

        buf = io.BytesIO()
        wb.save(buf)
        wb.close()
        buf.seek(0)
        return StreamingResponse(
            iter([buf.getvalue()]),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=phase1_single_dim_dataset.xlsx"},
        )


# ══════════════════════════════════════════════
#  主页面数据集管理 (Excel 上传 + 样本操作)
# ══════════════════════════════════════════════

@router.post("/dataset/import")
async def api_main_dataset_import(file: UploadFile = File(...)):
    """上传 Excel 测评样本文件，自动解析并缓存"""
    import openpyxl

    contents = await file.read()
    wb = openpyxl.load_workbook(io.BytesIO(contents), data_only=True)
    try:
        # 自动查找测评数据 sheet
        sheet_name = None
        for sn in wb.sheetnames:
            if "测评" in str(sn):
                sheet_name = sn
                break
        if not sheet_name:
            sheet_name = wb.sheetnames[0]

        ws = wb[sheet_name]
        headers = []
        for col in range(1, ws.max_column + 1):
            h = ws.cell(1, col).value
            headers.append(str(h).strip() if h else f"col{col}")

        # 读取所有数据行
        samples = []
        dims = set()
        for row_idx in range(2, ws.max_row + 1):
            row = {}
            for ci, h in enumerate(headers, 1):
                val = ws.cell(row_idx, ci).value
                row[h] = str(val).strip() if val is not None else ""
            if not any(v for v in row.values()):
                continue
            row.setdefault("被测模型输出", "")
            row.setdefault("评分结果", "")
            row.setdefault("得分", "")
            row.setdefault("问题说明", "")
            row.setdefault("是否需要人工复核", "")
            row.setdefault("测评阶段", "第一期")

            dim_no = row.get("维度编号", "")
            if dim_no:
                dims.add(dim_no)
            samples.append(row)
    finally:
        wb.close()

    dataset = {
        "datasetId": f"import-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "name": file.filename or "导入数据集",
        "total": len(samples),
        "dimensionCount": len(dims),
        "dimensionCoverage": sorted(dims),
        "importedAt": datetime.now().isoformat(),
        "samples": samples,
    }

    with get_imported_dataset_lock():
        imported = get_imported_dataset()
        imported.clear()
        imported.update(dataset)

    return success_response(data=dataset)


@router.get("/dataset/current")
def api_main_dataset_current():
    """获取当前导入的数据集"""
    imported = get_imported_dataset()
    if not imported:
        return success_response(data=None)
    data = dict(imported)
    # 不返回完整 samples 列表，只返回统计
    data["samples"] = None
    return success_response(data=data)


@router.get("/dataset/samples")
def api_main_dataset_samples(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    dim: str = Query(""),
    keyword: str = Query(""),
):
    """分页获取导入数据集的样本列表"""
    imported = get_imported_dataset()
    samples = imported.get("samples", [])
    if not samples:
        return success_response(data={"samples": [], "total": 0, "page": page, "page_size": page_size, "total_pages": 0})

    # 过滤
    filtered = samples
    if dim:
        filtered = [s for s in filtered if s.get("维度编号", "") == dim]
    if keyword:
        kw = keyword.lower()
        filtered = [s for s in filtered if
                    kw in str(s.get("样本编号", "")).lower()
                    or kw in str(s.get("测试维度", "")).lower()
                    or kw in str(s.get("被测模型输入", "")).lower()]

    total = len(filtered)
    total_pages = max(1, (total + page_size - 1) // page_size)
    start = (page - 1) * page_size
    end = start + page_size
    page_items = filtered[start:end]

    # 精简返回字段
    items = []
    for s in page_items:
        items.append({
            "样本编号": s.get("样本编号", ""),
            "维度编号": s.get("维度编号", ""),
            "测试维度": s.get("测试维度", ""),
            "简历层级": s.get("简历层级", ""),
            "被测模型输入": s.get("被测模型输入", ""),
            "参考标准输出": s.get("参考标准输出", ""),
            "被测模型输出": s.get("被测模型输出", ""),
            "评分结果": s.get("评分结果", ""),
            "得分": s.get("得分", ""),
            "问题说明": s.get("问题说明", ""),
            "测评阶段": s.get("测评阶段", ""),
            "构造方式": s.get("输入构造方式", ""),
        })

    return success_response(data={
        "samples": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    })


@router.post("/dataset/samples/{sample_id}/generate")
def api_main_dataset_generate(sample_id: str):
    """为指定样本调用被测模型生成输出"""
    imported = get_imported_dataset()
    samples = imported.get("samples", [])
    sample = next((s for s in samples if s.get("样本编号", "") == sample_id), None)
    if not sample:
        return error_response(f"样本 {sample_id} 不存在", 404)

    model_input = sample.get("被测模型输入", "")
    if not model_input.strip():
        return error_response("样本缺少「被测模型输入」", 400)

    cfg = get_tested_model_config()
    client = get_tested_model_client()

    messages = [
        {
            "role": "system",
            "content": (
                "你是一个人岗匹配分析模型。请根据岗位需求和候选人简历，"
                "输出简洁的人岗匹配分析。不要输出 JSON，不要输出思考过程。"
            ),
        },
        {
            "role": "user",
            "content": (
                f"{model_input}\n\n"
                "请输出格式：\n"
                "【匹配分析】列出3-6条关键理由，包含学历、专业/技能、经历、地点或风险点。\n"
                "【结论】综合匹配/基本匹配/不匹配或需重点关注 三选一，并给出一句建议。\n"
                "/no_think"
            ),
        },
    ]

    try:
        output = client.chat(
            model=cfg["model_name"],
            messages=messages,
            temperature=0.2,
            max_tokens=900,
        ).strip()
    except Exception as e:
        return error_response(f"模型调用失败: {e}")

    # 更新样本
    with get_imported_dataset_lock():
        sample["被测模型输出"] = output

    return success_response(data={"sampleId": sample_id, "modelOutput": output})


@router.post("/dataset/samples/{sample_id}/evaluate")
def api_main_dataset_evaluate(sample_id: str):
    """评测指定样本（调用裁判模型进行16维度评分）"""
    imported = get_imported_dataset()
    samples = imported.get("samples", [])
    sample = next((s for s in samples if s.get("样本编号", "") == sample_id), None)
    if not sample:
        return error_response(f"样本 {sample_id} 不存在", 404)

    model_output = sample.get("被测模型输出", "")
    if not model_output.strip():
        return error_response("请先生成「被测模型输出」", 400)

    eval_input = {
        "id": sample_id,
        "model_input": sample.get("被测模型输入", ""),
        "model_output": model_output,
        "gold_label": sample.get("参考标准输出", ""),
        "primary_scene": sample.get("测试维度", ""),
        "sub_scene": sample.get("简历层级", ""),
        "sample_type": sample.get("测试维度", ""),
        "task_type": sample.get("维度编号", ""),
        "测评维度": sample.get("测试维度", ""),
    }

    try:
        result = evaluator.evaluate(eval_input)
    except Exception as e:
        return error_response(f"评测模型调用失败: {e}")

    conclusion = result.get("conclusion", "")
    overall_score = result.get("overall_score", 0)
    suggestion = result.get("suggestion", "")

    # 更新样本
    with get_imported_dataset_lock():
        sample["评分结果"] = str(conclusion)
        sample["得分"] = str(overall_score)
        sample["问题说明"] = str(suggestion)

    return success_response(data={
        "sampleId": sample_id,
        "评分结果": conclusion,
        "得分": overall_score,
        "问题说明": suggestion,
        "raw": result,
    })


@router.post("/dataset/samples/batch-generate")
def api_main_dataset_batch_generate(sample_count: int = Query(10, ge=1, le=500)):
    """批量生成被测模型输出"""
    imported = get_imported_dataset()
    samples = imported.get("samples", [])
    if not samples:
        return error_response("无样本数据，请先导入数据集", 400)

    pending = [s for s in samples if not str(s.get("被测模型输出", "")).strip()]
    if not pending:
        return error_response("所有样本已有输出，无需生成", 400)

    target = pending[:sample_count]
    success = 0
    fail = 0

    for s in target:
        try:
            client = get_tested_model_client()
            resp = client.chat(messages=[{"role": "user", "content": str(s.get("被测模型输入", ""))}])
            with get_imported_dataset_lock():
                s["被测模型输出"] = str(resp) if resp else ""
            success += 1
        except Exception:
            fail += 1

    return success_response(data={
        "total": len(target),
        "success": success,
        "fail": fail,
    })


@router.post("/dataset/samples/batch-evaluate")
def api_main_dataset_batch_evaluate(
    sample_count: int = Query(10, ge=1, le=500),
    dimensions: str = Query("", description="逗号分隔的维度编号，如 D1,D2,D3，空表示全部"),
):
    """批量评测样本（先生成输出再评测）"""
    imported = get_imported_dataset()
    samples = imported.get("samples", [])
    if not samples:
        return error_response("无样本数据，请先导入数据集", 400)

    # 过滤维度
    dim_filter = [d.strip() for d in dimensions.split(",") if d.strip()] if dimensions else []

    # 筛选未评测样本
    pending = [s for s in samples if not str(s.get("评分结果", "")).strip()]
    target = pending[:sample_count]

    results = []
    success = 0
    fail = 0

    for s in target:
        sample_id = s.get("样本编号", "")
        model_output = str(s.get("被测模型输出", "")).strip()

        # 自动生成输出
        if not model_output:
            try:
                client = get_tested_model_client()
                resp = client.chat(messages=[{"role": "user", "content": str(s.get("被测模型输入", ""))}])
                model_output = str(resp) if resp else ""
                with get_imported_dataset_lock():
                    s["被测模型输出"] = model_output
            except Exception:
                fail += 1
                continue

        # 评测
        eval_input = {
            "id": sample_id,
            "model_input": s.get("被测模型输入", ""),
            "model_output": model_output,
            "gold_label": s.get("参考标准输出", ""),
            "primary_scene": s.get("测试维度", ""),
            "sub_scene": s.get("简历层级", ""),
            "sample_type": s.get("测试维度", ""),
            "task_type": s.get("维度编号", ""),
            "测评维度": s.get("测试维度", ""),
        }

        try:
            result = evaluator.evaluate(eval_input)
            conclusion = result.get("conclusion", "")
            overall_score = result.get("overall_score", 0)
            suggestion = result.get("suggestion", "")

            with get_imported_dataset_lock():
                s["评分结果"] = str(conclusion)
                s["得分"] = str(overall_score)
                s["问题说明"] = str(suggestion)

            results.append({
                "sampleId": sample_id,
                "评分结果": conclusion,
                "得分": overall_score,
                "问题说明": suggestion,
                "raw": result,
            })
            success += 1
        except Exception:
            fail += 1

    return success_response(data={
        "total": len(target),
        "success": success,
        "fail": fail,
        "results": results,
    })


@router.get("/dataset/export")
def api_main_dataset_export(format: str = Query("json", description="json / csv / word")):
    """导出导入的数据集（含评测结果）"""
    imported = get_imported_dataset()
    samples = imported.get("samples", [])
    if not samples:
        return error_response("无数据可导出", 400)

    if format == "csv":
        import csv as _csv
        output = io.StringIO()
        if samples:
            headers = list(samples[0].keys())
            writer = _csv.DictWriter(output, fieldnames=headers)
            writer.writeheader()
            for s in samples:
                # 序列化复杂值为字符串
                row = {k: str(v) if not isinstance(v, (str, int, float, type(None))) else (v or "")
                       for k, v in s.items()}
                writer.writerow(row)
        output.seek(0)
        return StreamingResponse(
            io.BytesIO(output.getvalue().encode('utf-8-sig')),
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=dataset-export.csv"},
        )

    if format == "word":
        from docx import Document
        from docx.shared import Inches, Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        doc = Document()
        style = doc.styles['Normal']
        style.font.name = 'Microsoft YaHei'
        style.font.size = Pt(10)

        title = doc.add_heading('人岗匹配模型评测报告', level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_paragraph(f'样本总数: {len(samples)}')
        doc.add_paragraph(f'导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M")}')
        doc.add_paragraph('')

        # 统计
        evaluated = [s for s in samples if str(s.get("评分结果", "")).strip()]
        if evaluated:
            scores = [float(s.get("得分", 0)) for s in evaluated]
            doc.add_paragraph(f'已评测: {len(evaluated)} 条')
            doc.add_paragraph(f'平均得分: {sum(scores)/len(scores):.1f}')
            doc.add_paragraph(f'合格率: {sum(1 for v in scores if v >= 80)/len(scores)*100:.1f}%')
            doc.add_paragraph('')

        # 表格
        if samples:
            headers = ["样本编号", "维度编号", "测试维度", "简历层级", "评分结果", "得分", "问题说明"]
            table = doc.add_table(rows=1, cols=len(headers))
            table.style = 'Light Grid Accent 1'
            for i, h in enumerate(headers):
                table.rows[0].cells[i].text = h
            for s in samples[:100]:  # 最多100条
                row = table.add_row()
                for i, k in enumerate(headers):
                    row.cells[i].text = str(s.get(k, "") or "")

        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": "attachment; filename=eval-report.docx"},
        )

    # 默认 JSON
    output = io.StringIO()
    output.write(json.dumps(samples, ensure_ascii=False, indent=2, default=str))
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=dataset-export.json"},
    )
