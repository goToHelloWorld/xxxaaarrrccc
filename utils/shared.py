"""应用层共享状态 —— 解决 app.py 与 routes/ 之间的循环导入

通过模块级单例集中管理：
- evaluator 实例（QwenEvaluator）
- 数据集缓存（线程安全）
"""

from __future__ import annotations

import threading

from evaluator import QwenEvaluator

# ── 评测器实例（应用启动时创建）──
evaluator = QwenEvaluator()

# ── 线程安全的数据集缓存 ──
_dataset_lock = threading.Lock()
_generated_datasets: dict[str, dict] = {}
_current_task_dataset: dict[str, dict] = {}

# ── Phase1 单维度控制变量测评数据集缓存 ──
_phase1_datasets: dict[str, dict] = {}
_phase1_lock = threading.Lock()


def get_generated_datasets() -> dict[str, dict]:
    """线程安全读取数据集缓存（仅用于读操作）"""
    return _generated_datasets


def get_dataset_lock() -> threading.Lock:
    return _dataset_lock


def get_current_task_dataset() -> dict[str, dict]:
    return _current_task_dataset


def get_phase1_datasets() -> dict[str, dict]:
    return _phase1_datasets


def get_phase1_lock() -> threading.Lock:
    return _phase1_lock

# ── Phase1 Pipeline 数据集缓存 ──
_pipeline_datasets: dict[str, dict] = {}
_pipeline_lock = threading.Lock()


def get_pipeline_datasets() -> dict[str, dict]:
    return _pipeline_datasets


def get_pipeline_lock() -> threading.Lock:
    return _pipeline_lock


# ── 被测模型动态配置 ──
from evaluator import API_BASE_URL, API_KEY, GEN_MODEL_NAME, OpenAICompatibleClient

_tested_model_config: dict = {
    "api_base_url": API_BASE_URL,
    "api_key": API_KEY,
    "model_name": GEN_MODEL_NAME,
}
_tested_model_client: OpenAICompatibleClient | None = None
_model_config_lock = threading.RLock()


def get_tested_model_config() -> dict:
    """返回当前被测模型配置"""
    return dict(_tested_model_config)


def update_tested_model_config(config: dict) -> None:
    """更新被测模型配置并重建客户端"""
    global _tested_model_config, _tested_model_client
    with _model_config_lock:
        _tested_model_config.update({k: v for k, v in config.items() if k in _tested_model_config})
        _tested_model_client = OpenAICompatibleClient(
            api_base_url=_tested_model_config["api_base_url"],
            api_key=_tested_model_config["api_key"],
        )


def get_tested_model_client() -> OpenAICompatibleClient:
    """获取被测模型客户端（若未配置则创建默认）"""
    global _tested_model_client
    if _tested_model_client is None:
        _tested_model_client = OpenAICompatibleClient(
            api_base_url=_tested_model_config["api_base_url"],
            api_key=_tested_model_config["api_key"],
        )
    return _tested_model_client


def get_model_config_lock() -> threading.Lock:
    return _model_config_lock


# ── 主页面导入数据集缓存 ──
_imported_dataset: dict = {}
_imported_dataset_lock = threading.Lock()


def get_imported_dataset() -> dict:
    return _imported_dataset


def get_imported_dataset_lock() -> threading.Lock:
    return _imported_dataset_lock
