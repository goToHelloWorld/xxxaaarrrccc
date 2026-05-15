"""被测模型 API 配置管理"""

from __future__ import annotations

from fastapi import APIRouter

from utils.shared import (
    get_model_config_lock,
    get_tested_model_config,
    update_tested_model_config,
)

router = APIRouter()


def _success(data=None, message="success"):
    return {"code": 200, "message": message, "data": data}


@router.get("/api/model-config")
def api_get_model_config():
    cfg = get_tested_model_config()
    key = cfg.get("api_key", "")
    masked = key[:4] + "***" + key[-4:] if len(key) > 8 else "***"
    return _success({
        "apiBaseUrl": cfg["api_base_url"],
        "apiKey": masked,
        "modelName": cfg["model_name"],
    })


@router.post("/api/model-config")
def api_update_model_config(payload: dict):
    with get_model_config_lock():
        update_tested_model_config({
            "api_base_url": str(payload.get("apiBaseUrl", "")).strip(),
            "api_key": str(payload.get("apiKey", "")).strip(),
            "model_name": str(payload.get("modelName", "")).strip(),
        })
    cfg = get_tested_model_config()
    return _success(message="配置已保存", data={
        "apiBaseUrl": cfg["api_base_url"],
        "apiKey": "***" + cfg["api_key"][-4:] if len(cfg["api_key"]) > 4 else "***",
        "modelName": cfg["model_name"],
    })
