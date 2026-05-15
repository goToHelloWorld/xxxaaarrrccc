"""任务管理 API — 测评任务追踪、历史记录、模型复测"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from utils.shared import (
    get_imported_dataset,
    get_tested_model_config,
    update_tested_model_config,
)

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

TASKS_FILE = Path(__file__).resolve().parent.parent / "data" / "tasks.jsonl"


def _read_tasks() -> list[dict[str, Any]]:
    if not TASKS_FILE.exists():
        return []
    tasks = []
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    tasks.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return tasks


def _append_task(task: dict[str, Any]) -> None:
    TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TASKS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(task, ensure_ascii=False) + "\n")


def _update_task(task_id: str, updates: dict[str, Any]) -> dict | None:
    tasks = _read_tasks()
    for t in tasks:
        if t.get("id") == task_id:
            t.update(updates)
            break
    else:
        return None
    # 重写文件
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    return next((t for t in tasks if t.get("id") == task_id), None)


def success_response(data: Any = None) -> dict:
    return {"code": 200, "message": "success", "data": data}


def error_response(message: str, code: int = 400) -> dict:
    return {"code": code, "message": message, "data": None}


@router.get("")
def list_tasks():
    """获取所有测评任务"""
    tasks = _read_tasks()
    return success_response(tasks)


@router.post("")
def create_task():
    """用当前导入的数据集和模型配置创建新任务"""
    dataset = get_imported_dataset()
    if not dataset or not dataset.get("samples"):
        return error_response("请先导入数据集")

    config = get_tested_model_config()
    task_id = f"task-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"

    task = {
        "id": task_id,
        "modelName": config.get("model_name", ""),
        "modelConfig": config,
        "datasetName": dataset.get("fileName", "未命名"),
        "totalSamples": dataset.get("total", 0),
        "evaluatedSamples": sum(
            1 for s in dataset.get("samples", [])
            if str(s.get("评分结果", "")).strip()
        ),
        "dimensions": dataset.get("dimensions", []),
        "status": "in_progress",
        "createdAt": datetime.now().isoformat(),
        "completedAt": None,
    }
    _append_task(task)
    return success_response(task)


@router.post("/{task_id}/complete")
def complete_task(task_id: str):
    """标记任务为已完成"""
    updated = _update_task(task_id, {
        "status": "completed",
        "completedAt": datetime.now().isoformat(),
    })
    if not updated:
        return error_response("任务不存在", 404)

    # 更新已评测样本数
    dataset = get_imported_dataset()
    if dataset:
        count = sum(
            1 for s in dataset.get("samples", [])
            if str(s.get("评分结果", "")).strip()
        )
        updated = _update_task(task_id, {"evaluatedSamples": count})

    return success_response(updated)


@router.post("/{task_id}/retest")
def retest_task(task_id: str):
    """对已有任务进行复测 — 保留模型配置，清空数据集以导入新数据"""
    tasks = _read_tasks()
    task = next((t for t in tasks if t.get("id") == task_id), None)
    if not task:
        return error_response("任务不存在", 404)

    # 恢复模型配置
    config = task.get("modelConfig", {})
    if config:
        update_tested_model_config(config)

    return success_response({
        "message": "已恢复模型配置，请导入新数据集开始复测",
        "modelConfig": config,
    })
