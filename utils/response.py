"""统一 API 响应格式 —— 避免循环导入"""

from __future__ import annotations

from typing import Any


def success_response(data: Any = None, message: str = "success", **kwargs: Any) -> dict[str, Any]:
    """统一成功响应格式"""
    resp: dict[str, Any] = {"code": 200, "message": message, "data": data}
    resp.update(kwargs)
    return resp


def error_response(message: str, code: int = 400, **kwargs: Any) -> dict[str, Any]:
    """统一错误响应格式"""
    resp: dict[str, Any] = {"code": code, "message": message, "data": None}
    resp.update(kwargs)
    return resp
