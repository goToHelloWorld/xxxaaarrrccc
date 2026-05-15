"""人岗匹配模型评测系统 —— FastAPI 入口 (v2.0)

职责:
- 应用初始化与路由注册
- 统一 API 响应格式
- 健康检查与静态文件服务

路由已拆分到 routes/ 目录:
- routes/samples.py    — 样本浏览 API
- routes/evaluation.py — 评测管理 API
- routes/report.py     — 报告导出 API

共享工具: utils/ | 配置: config.py | 映射: mapping.py
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from utils.shared import evaluator

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("app")

# ── 应用初始化 ──
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

# 创建运行时必需的目录
for _dir in ["data/jsonl", "data/eval_results", "data/config/uploaded_datasets"]:
    (BASE_DIR / _dir).mkdir(parents=True, exist_ok=True)

app = FastAPI(title="人岗匹配模型评测系统", version="2.0.0")

# 静态文件
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# 启动时检查 .env 配置
_api_key = os.getenv("EVAL_API_KEY", "")
if not _api_key:
    logger.warning("EVAL_API_KEY 未配置，模型调用功能不可用。请在 .env 文件中设置 API Key。")

# ── 注册路由模块 ──
from routes.samples import router as samples_router
from routes.evaluation import router as evaluation_router
from routes.report import router as report_router
from routes.phase1_pipeline import router as phase1_pipeline_router
from routes.config_management import router as config_router
from routes.task_management import router as task_router

app.include_router(samples_router)
app.include_router(evaluation_router)
app.include_router(report_router)
app.include_router(phase1_pipeline_router)
app.include_router(config_router)
app.include_router(task_router)


# ══════════════════════════════════════════════
#  基础端点
# ══════════════════════════════════════════════

@app.get("/")
def index():
    """Serve Vite-built index.html in production, or static/index.html as fallback"""
    dist_index = STATIC_DIR / "dist" / "index.html"
    if dist_index.exists():
        return FileResponse(str(dist_index))
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/health")
def api_health():
    return {"code": 200, "message": "ok", "data": {"version": "2.0.0", "model_name": evaluator.model_name}}


# ══════════════════════════════════════════════
#  启动
# ══════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=9002, reload=True)
