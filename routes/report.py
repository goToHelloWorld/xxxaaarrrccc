"""报告导出相关 API 路由"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from tools.jsonl_utils import read_jsonl
from utils.response import error_response, success_response

router = APIRouter(prefix="/api", tags=["report"])

BASE_DIR = Path(__file__).resolve().parent.parent


class ExportRequest(BaseModel):
    phase: int = 1
    conclusion: Optional[str] = None


@router.post("/export/report")
def api_export_report(req: ExportRequest):
    """生成 Word 评测分析报告"""
    from tools.generate_report import generate_report
    buf = generate_report(req.phase)
    filename = f"人岗匹配评测报告_phase{req.phase}.docx"
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.post("/export/excel")
def api_export_excel(req: ExportRequest):
    """导出 Excel 明细表（返回 JSON 供前端 SheetJS 生成）"""
    results_path = BASE_DIR / "data" / "jsonl" / "job_match_eval_results.jsonl"
    if not results_path.exists():
        return error_response(message="暂无评测结果", code=404)

    all_results = read_jsonl(results_path)
    return success_response(data={"results": all_results, "total": len(all_results)})
