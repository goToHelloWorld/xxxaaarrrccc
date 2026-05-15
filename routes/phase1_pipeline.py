"""
人岗匹配第一期测评数据集处理系统 — API 端点

流水线步骤:
  POST /import          → 上传原始数据文件
  POST /{id}/parse      → 解析为 SourceResume
  POST /{id}/classify   → 三等级分类
  POST /{id}/select     → 每类抽取10条
  POST /{id}/generate   → 生成480条样本
  GET  /{id}            → 获取流水线完整状态
  GET  /{id}/samples    → 分页查询样本
  GET  /{id}/samples/{sid}  → 单条样本详情
  POST /{id}/samples/{sid}/model-output → 更新模型输出
  POST /{id}/samples/{sid}/score        → 更新评分
  GET  /{id}/export     → 导出文件
  GET  /datasets        → 列出所有流水线数据集
"""

from fastapi import APIRouter, UploadFile, File, Form, Query, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
import io

from utils.response import success_response, error_response
from utils.shared import get_pipeline_datasets, get_pipeline_lock
from utils.phase1_pipeline.models import PipelineDataset
from utils.phase1_pipeline.importer import import_from_bytes, detect_fields
from utils.phase1_pipeline.resume_parser import parse_resumes
from utils.phase1_pipeline.classifier import classify_resumes
from utils.phase1_pipeline.selector import select_base_resumes
from utils.phase1_pipeline.generator import generate_phase1_dataset_batch, get_generation_stats
from utils.phase1_pipeline.validator import validate_phase1_dataset
from utils.phase1_pipeline.exporter import export_to_excel, export_to_csv, export_to_json

router = APIRouter(prefix="/api/phase1-pipeline", tags=["phase1-pipeline"])

PIPELINES = get_pipeline_datasets()
LOCK = get_pipeline_lock()


def _get_pipeline(pipeline_id: str) -> PipelineDataset:
    """获取流水线数据集，不存在则抛 404"""
    ds = PIPELINES.get(pipeline_id)
    if ds is None:
        raise HTTPException(status_code=404, detail=f"数据集 {pipeline_id} 不存在")
    return ds


# ══════════════════════════════════════════════
#  Step 1: 导入原始数据
# ══════════════════════════════════════════════

@router.post("/import")
async def import_raw_data(file: UploadFile = File(...)):
    """上传原始数据文件（CSV/Excel/JSON/JSONL）"""
    try:
        content = await file.read()
        raw_samples = import_from_bytes(content, file.filename or "upload.csv")
    except ValueError as e:
        return error_response(str(e), code=400)
    except Exception as e:
        return error_response(f"文件解析失败: {str(e)}", code=500)

    # 检测字段映射
    if hasattr(raw_samples[0], "__dict__"):
        first_record = raw_samples[0].__dict__
    else:
        first_record = raw_samples[0]

    field_report = detect_fields([{"query": s.原始输入, "expected_output": s.原始参考输出}
                                   for s in raw_samples[:1]])

    ds = PipelineDataset.new(name=file.filename or "未命名数据集")
    ds.raw_samples = raw_samples
    ds.stats["raw_count"] = len(raw_samples)
    ds.stats["field_report"] = field_report

    with LOCK:
        PIPELINES[ds.dataset_id] = ds

    return success_response({
        "dataset_id": ds.dataset_id,
        "name": ds.name,
        "raw_count": len(raw_samples),
        "field_report": field_report,
        "preview": [{
            "原始样本编号": s.原始样本编号,
            "原始输入": s.原始输入[:200] + ("..." if len(s.原始输入) > 200 else ""),
            "原始参考输出": s.原始参考输出[:200] + ("..." if len(s.原始参考输出) > 200 else ""),
        } for s in raw_samples[:10]],
    }, message=f"成功导入 {len(raw_samples)} 条原始样本")


# ══════════════════════════════════════════════
#  Step 2: 解析原始数据
# ══════════════════════════════════════════════

@router.post("/{pipeline_id}/parse")
def parse_raw_data(pipeline_id: str):
    """解析原始样本为 SourceResume"""
    ds = _get_pipeline(pipeline_id)

    if not ds.raw_samples:
        return error_response("请先导入原始数据", code=400)

    resumes = parse_resumes(ds.raw_samples)
    ds.source_resumes = resumes
    ds.stats["resume_count"] = len(resumes)

    with LOCK:
        PIPELINES[pipeline_id] = ds

    return success_response({
        "resume_count": len(resumes),
        "preview": [r.to_dict() for r in resumes[:10]],
    }, message=f"成功解析 {len(resumes)} 条标准化简历")


# ══════════════════════════════════════════════
#  Step 3: 简历层级分类
# ══════════════════════════════════════════════

@router.post("/{pipeline_id}/classify")
def classify_resume_levels(pipeline_id: str):
    """按简历层级分为三类"""
    ds = _get_pipeline(pipeline_id)

    if not ds.source_resumes:
        return error_response("请先解析原始数据", code=400)

    result = classify_resumes(ds.source_resumes)
    ds.classified = result

    stats = {
        "实习生/应届生": len(result.get("实习生/应届生", [])),
        "初级/中级": len(result.get("初级/中级", [])),
        "高级/专家": len(result.get("高级/专家", [])),
    }

    with LOCK:
        PIPELINES[pipeline_id] = ds

    return success_response({
        "classification_stats": stats,
        "classified": {
            level: [r.to_dict() for r in resumes]
            for level, resumes in result.items()
        },
    }, message="分类完成")


# ══════════════════════════════════════════════
#  Step 4: 每类抽取 10 条
# ══════════════════════════════════════════════

@router.post("/{pipeline_id}/select")
def select_resume_pool(pipeline_id: str, count_per_level: int = 10):
    """每类抽取高质量样本"""
    ds = _get_pipeline(pipeline_id)

    if not ds.classified:
        return error_response("请先进行分类", code=400)

    result = select_base_resumes(ds.classified, count_per_level)
    ds.selected_pool = result["入选样本列表"]
    ds.stats["pool_count"] = result["总数"]
    ds.stats["selection"] = result["统计信息"]

    with LOCK:
        PIPELINES[pipeline_id] = ds

    return success_response({
        "总数": result["总数"],
        "实习生应届生数量": result["实习生应届生数量"],
        "初级中级数量": result["初级中级数量"],
        "高级专家数量": result["高级专家数量"],
        "缺口提示": result["缺口提示"],
        "统计信息": result["统计信息"],
        "入选样本": [r.to_dict() for r in result["入选样本列表"]],
    }, message=f"已选取 {result['总数']} 条基础简历")


# ══════════════════════════════════════════════
#  Step 5: 生成 480 条测评样本
# ══════════════════════════════════════════════

@router.post("/{pipeline_id}/generate")
def generate_samples(pipeline_id: str):
    """生成 480 条一期测评样本"""
    ds = _get_pipeline(pipeline_id)

    if not ds.selected_pool:
        return error_response("请先抽取基础简历池", code=400)

    samples = generate_phase1_dataset_batch(ds.selected_pool)
    ds.generated_samples = samples

    # 校验
    validation = validate_phase1_dataset(samples)
    ds.validation_errors = validation.get("错误", [])
    ds.validation_warnings = validation.get("警告", [])

    # 统计
    gen_stats = get_generation_stats(samples, len(ds.selected_pool))
    ds.stats["gen_stats"] = gen_stats

    with LOCK:
        PIPELINES[pipeline_id] = ds

    return success_response({
        "总样本数": gen_stats["总样本数"],
        "基础简历数量": gen_stats["基础简历数量"],
        "覆盖维度": gen_stats["覆盖维度"],
        "每个维度样本数": gen_stats["每个维度样本数"],
        "需人工复核数": gen_stats["需人工复核数"],
        "校验结果": validation,
        "各层级样本数": gen_stats["各层级样本数"],
        "各维度样本数": gen_stats["各维度样本数"],
    }, message=f"成功生成 {gen_stats['总样本数']} 条测评样本")


# ══════════════════════════════════════════════
#  获取流水线状态
# ══════════════════════════════════════════════

@router.get("/datasets")
def list_datasets():
    """列出所有流水线数据集"""
    datasets = []
    for ds_id, ds in PIPELINES.items():
        datasets.append({
            "dataset_id": ds.dataset_id,
            "name": ds.name,
            "created_at": ds.created_at,
            "raw_count": ds.stats.get("raw_count", 0),
            "resume_count": len(ds.source_resumes),
            "pool_count": len(ds.selected_pool),
            "sample_count": len(ds.generated_samples),
        })
    return success_response({"datasets": datasets, "total": len(datasets)})


@router.get("/{pipeline_id}")
def get_pipeline_status(pipeline_id: str):
    """获取流水线完整状态"""
    ds = _get_pipeline(pipeline_id)

    return success_response({
        "dataset_id": ds.dataset_id,
        "name": ds.name,
        "created_at": ds.created_at,
        "stats": {
            "raw_count": ds.stats.get("raw_count", 0),
            "resume_count": ds.stats.get("resume_count", len(ds.source_resumes)),
            "classified_levels": {
                k: len(v) for k, v in (ds.classified or {}).items()
            },
            "pool_count": len(ds.selected_pool),
            "sample_count": len(ds.generated_samples),
        },
        "steps_completed": {
            "import": bool(ds.raw_samples),
            "parse": bool(ds.source_resumes),
            "classify": bool(ds.classified),
            "select": bool(ds.selected_pool),
            "generate": bool(ds.generated_samples),
        },
        "validation": {
            "errors": ds.validation_errors,
            "warnings": ds.validation_warnings,
        },
    })


# ══════════════════════════════════════════════
#  样本查询
# ══════════════════════════════════════════════

@router.get("/{pipeline_id}/samples")
def list_samples(
    pipeline_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    dim: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
):
    """分页查询测评样本"""
    ds = _get_pipeline(pipeline_id)
    samples = ds.generated_samples or []

    # 过滤
    if dim:
        samples = [s for s in samples if s.维度编号 == dim]
    if level:
        samples = [s for s in samples if s.简历层级 == level]
    if keyword:
        kw = keyword.lower()
        samples = [s for s in samples
                   if kw in s.被测模型输入.lower() or kw in s.样本编号.lower()
                   or kw in s.测评维度.lower()]

    total = len(samples)
    start = (page - 1) * page_size
    end = start + page_size

    return success_response({
        "items": [s.to_dict() for s in samples[start:end]],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    })


@router.get("/{pipeline_id}/samples/{sample_id}")
def get_sample_detail(pipeline_id: str, sample_id: str):
    """获取单条样本详情"""
    ds = _get_pipeline(pipeline_id)

    for s in (ds.generated_samples or []):
        if s.样本编号 == sample_id:
            return success_response(s.to_dict())

    return error_response(f"样本 {sample_id} 不存在", code=404)


# ══════════════════════════════════════════════
#  模型输出 & 评分更新
# ══════════════════════════════════════════════

@router.post("/{pipeline_id}/samples/{sample_id}/model-output")
def update_model_output(pipeline_id: str, sample_id: str,
                        body: dict):
    """更新或生成模型输出"""
    ds = _get_pipeline(pipeline_id)

    mode = body.get("mode", "manual")
    model_output = body.get("modelOutput", body.get("model_output", ""))

    for s in (ds.generated_samples or []):
        if s.样本编号 == sample_id:
            if mode == "generate":
                # 生成模式（预留，后续可接真实模型）
                s.被测模型输出 = f"[自动生成] 基于被测模型推理的模拟输出\n\n{s.被测模型输入[:200]}"
            else:
                s.被测模型输出 = model_output
            with LOCK:
                PIPELINES[pipeline_id] = ds
            return success_response(s.to_dict(), message="模型输出已更新")

    return error_response(f"样本 {sample_id} 不存在", code=404)


@router.post("/{pipeline_id}/samples/{sample_id}/score")
def update_score(pipeline_id: str, sample_id: str, body: dict):
    """更新评分结果"""
    ds = _get_pipeline(pipeline_id)

    mode = body.get("mode", "manual")

    for s in (ds.generated_samples or []):
        if s.样本编号 == sample_id:
            if mode == "evaluate":
                s.评分结果 = "[自动评测] 待接真实评测模型"
                s.得分 = None
            else:
                s.评分结果 = body.get("scoreResult", body.get("评分结果", ""))
                s.得分 = body.get("score", body.get("得分"))
                s.问题说明 = body.get("issueNote", body.get("问题说明", ""))
            with LOCK:
                PIPELINES[pipeline_id] = ds
            return success_response(s.to_dict(), message="评分已更新")

    return error_response(f"样本 {sample_id} 不存在", code=404)


# ══════════════════════════════════════════════
#  导出
# ══════════════════════════════════════════════

@router.get("/{pipeline_id}/export")
def export_dataset(pipeline_id: str, format: str = Query("xlsx")):
    """导出数据集"""
    ds = _get_pipeline(pipeline_id)

    result = {
        "name": ds.name,
        "created_at": ds.created_at,
        "dataset_id": ds.dataset_id,
        "raw_count": ds.stats.get("raw_count", 0),
        "resume_count": len(ds.source_resumes),
        "pool_count": len(ds.selected_pool),
        "sample_count": len(ds.generated_samples),
        "classified": ds.classified or {},
        "selected_pool": ds.selected_pool or [],
        "generated_samples": ds.generated_samples or [],
        "stats": ds.stats,
        "gen_stats": ds.stats.get("gen_stats", {}),
    }

    if format == "xlsx":
        excel_bytes = export_to_excel(result)
        filename = f"phase1_dataset_{ds.dataset_id}.xlsx"
        return StreamingResponse(
            excel_bytes,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    elif format == "csv":
        csv_io = export_to_csv(ds.generated_samples or [])
        return StreamingResponse(
            io.StringIO(csv_io.getvalue()),
            media_type="text/csv; charset=utf-8-sig",
            headers={"Content-Disposition": f"attachment; filename=phase1_samples_{ds.dataset_id}.csv"},
        )

    elif format == "json":
        json_str = export_to_json(result)
        return StreamingResponse(
            io.BytesIO(json_str.encode("utf-8")),
            media_type="application/json; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename=phase1_dataset_{ds.dataset_id}.json"},
        )

    return error_response(f"不支持的导出格式: {format}", code=400)


