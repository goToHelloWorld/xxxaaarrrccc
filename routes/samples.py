"""样本浏览相关 API 路由"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Query

from config import PHASE_DATASETS
from tools.jsonl_utils import read_jsonl
from utils.response import error_response, success_response

router = APIRouter(prefix="/api", tags=["samples"])

BASE_DIR = Path(__file__).resolve().parent.parent


@router.get("/datasets")
def api_get_datasets():
    """返回三阶段数据集配置"""
    return success_response(data=list(PHASE_DATASETS.values()))


@router.get("/samples/{phase}")
def api_get_samples(
    phase: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    sample_type: Optional[str] = None,
    keyword: Optional[str] = None,
):
    """分页获取指定阶段的样本列表"""
    cfg = PHASE_DATASETS.get(phase)
    if cfg is None:
        return error_response(message=f"无效阶段: {phase}", code=400)

    files = cfg.get("files", [])
    all_samples: list[dict] = []
    for fname in files:
        fp = BASE_DIR / fname
        if fp.exists():
            for row in read_jsonl(fp):
                row["_phase"] = phase
                all_samples.append(row)

    if not all_samples:
        return error_response(message="数据集文件不存在", code=404)

    if sample_type:
        all_samples = [s for s in all_samples if s.get("sample_type") == sample_type]
    if keyword:
        kw = keyword.lower()
        all_samples = [
            s for s in all_samples
            if kw in str(s.get("model_input", "")).lower()
            or kw in str(s.get("sub_scene", "")).lower()
            or kw in str(s.get("primary_scene", "")).lower()
        ]

    total = len(all_samples)
    total_pages = max(1, (total + page_size - 1) // page_size)
    start = (page - 1) * page_size
    end = start + page_size
    page_data = all_samples[start:end]

    slim = [
        {
            "id": s.get("id", ""),
            "primary_scene": s.get("primary_scene", ""),
            "sub_scene": s.get("sub_scene", ""),
            "sample_type": s.get("sample_type", ""),
            "task_type": s.get("task_type", ""),
            "model_input": s.get("model_input", ""),
            "model_output": s.get("model_output", ""),
            "gold_label": s.get("gold_label", ""),
            "_phase": s.get("_phase", phase),
        }
        for s in page_data
    ]

    return success_response(
        data={"samples": slim, "total": total, "page": page, "page_size": page_size, "total_pages": total_pages},
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/sample-types/{phase}")
def api_get_sample_types(phase: int):
    """返回指定阶段可用的样本类型列表"""
    cfg = PHASE_DATASETS.get(phase)
    if cfg is None:
        return error_response(message=f"无效阶段: {phase}", code=400)

    types_set: set[str] = set()
    for fname in cfg.get("files", []):
        fp = BASE_DIR / fname
        if fp.exists():
            for row in read_jsonl(fp):
                types_set.add(row.get("sample_type", ""))
    types = sorted(types_set)
    return success_response(data=types)


@router.get("/evaluation/candidate-samples")
def api_candidate_samples(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    keyword: Optional[str] = None,
    sample_type: Optional[str] = None,
    primary_dimension: Optional[str] = None,
    risk_ability: Optional[str] = None,
    is_augmented_param: Optional[bool] = None,
    is_high_risk: Optional[bool] = None,
):
    """获取候选样本池（支持多维度筛选）"""
    phase_cfg = PHASE_DATASETS.get(1)
    all_samples: list[dict] = []
    for fname in phase_cfg.get("files", []):
        fp = BASE_DIR / fname
        if fp.exists():
            for row in read_jsonl(fp):
                row["_phase"] = 1
                all_samples.append(row)

    if sample_type:
        all_samples = [s for s in all_samples if s.get("sample_type") == sample_type]
    if keyword:
        kw = keyword.lower()
        all_samples = [s for s in all_samples if kw in str(s.get("model_input", "")).lower()]

    total = len(all_samples)
    total_pages = max(1, (total + page_size - 1) // page_size)
    start = (page - 1) * page_size
    end = start + page_size
    page_data = all_samples[start:end]

    slim = [
        {
            "id": s.get("id", ""),
            "primary_scene": s.get("primary_scene", ""),
            "sub_scene": s.get("sub_scene", ""),
            "sample_type": s.get("sample_type", ""),
            "task_type": s.get("task_type", ""),
            "model_input": s.get("model_input", ""),
            "model_output": s.get("model_output", ""),
            "gold_label": s.get("gold_label", ""),
        }
        for s in page_data
    ]

    return success_response(
        data={"total": total, "list": slim, "page": page, "page_size": page_size, "total_pages": total_pages},
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
