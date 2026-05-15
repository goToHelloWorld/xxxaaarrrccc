"""
原始数据导入器 — 支持 CSV / Excel / JSON
自动识别 query / expected_output 字段并映射为中文标准字段
"""

import csv
import io
import json
import os
from typing import Optional

from .models import RawSample


def import_file(file_path: str) -> list[RawSample]:
    """根据扩展名自动选择解析器，返回 RawSample 列表"""
    ext = os.path.splitext(file_path)[1].lower()

    if ext in (".csv", ".tsv", ".txt"):
        records = _read_csv(file_path)
    elif ext in (".xlsx", ".xls"):
        records = _read_excel(file_path)
    elif ext == ".json":
        records = _read_json(file_path)
    elif ext == ".jsonl":
        records = _read_jsonl(file_path)
    else:
        raise ValueError(f"不支持的文件格式: {ext}。请使用 CSV / Excel / JSON / JSONL。")

    if not records:
        raise ValueError("文件中未读取到任何数据行。")

    samples = []
    for i, row in enumerate(records):
        sample = RawSample.from_dict(row, idx=i)
        # 过滤完全空的样本
        if sample.原始输入.strip() or sample.原始参考输出.strip():
            samples.append(sample)

    if not samples:
        raise ValueError("未识别到有效的 query/input 或 expected_output 字段。")

    return samples


def import_from_bytes(data: bytes, filename: str) -> list[RawSample]:
    """从字节流导入（用于 API 上传）"""
    ext = os.path.splitext(filename)[1].lower()

    if ext in (".csv", ".tsv", ".txt"):
        text = data.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        records = list(reader)
    elif ext in (".xlsx", ".xls"):
        records = _read_excel_bytes(data)
    elif ext == ".json":
        records = json.loads(data.decode("utf-8"))
        if isinstance(records, dict):
            records = records.get("data", records.get("rows", [records]))
        if not isinstance(records, list):
            raise ValueError("JSON 数据格式不正确，需要数组或包含 data/rows 字段的对象。")
    elif ext == ".jsonl":
        text = data.decode("utf-8-sig")
        records = []
        for line in text.strip().split("\n"):
            if line.strip():
                records.append(json.loads(line))
    else:
        raise ValueError(f"不支持的文件格式: {ext}")

    if not records:
        raise ValueError("文件中未读取到任何数据行。")

    samples = []
    for i, row in enumerate(records):
        sample = RawSample.from_dict(row, idx=i)
        if sample.原始输入.strip() or sample.原始参考输出.strip():
            samples.append(sample)

    return samples


def detect_fields(records: list[dict]) -> dict:
    """检测字段映射情况，返回字段识别报告"""
    if not records:
        return {"fields": [], "mapped_query": None, "mapped_expected": None, "warning": "无数据"}

    all_keys = list(records[0].keys())
    mapped_query = None
    mapped_expected = None

    query_candidates = ["query", "input", "原始输入", "model_input", "prompt", "instruction"]
    expected_candidates = ["expected_output", "output", "原始参考输出", "reference",
                           "gold_label", "expected", "label"]

    for key in all_keys:
        kl = key.lower().strip()
        if mapped_query is None:
            for cand in query_candidates:
                if cand.lower() == kl or cand in key:
                    mapped_query = key
                    break
        if mapped_expected is None:
            for cand in expected_candidates:
                if cand.lower() == kl or cand in key:
                    mapped_expected = key
                    break

    return {
        "all_fields": all_keys,
        "mapped_query": mapped_query,
        "mapped_expected": mapped_expected,
        "field_count": len(all_keys),
    }


# ── 内部读取函数 ──────────────────────────────────────

def _read_csv(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _read_excel(path: str) -> list[dict]:
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise ImportError("需要安装 openpyxl: pip install openpyxl")

    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []

    headers = [str(h) if h else f"col_{i}" for i, h in enumerate(rows[0])]
    records = []
    for row in rows[1:]:
        rec = {}
        for i, val in enumerate(row):
            if i < len(headers):
                rec[headers[i]] = str(val) if val is not None else ""
        records.append(rec)
    wb.close()
    return records


def _read_excel_bytes(data: bytes) -> list[dict]:
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise ImportError("需要安装 openpyxl: pip install openpyxl")

    wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []

    headers = [str(h) if h else f"col_{i}" for i, h in enumerate(rows[0])]
    records = []
    for row in rows[1:]:
        rec = {}
        for i, val in enumerate(row):
            if i < len(headers):
                rec[headers[i]] = str(val) if val is not None else ""
        records.append(rec)
    wb.close()
    return records


def _read_json(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("data", data.get("rows", [data]))
    if not isinstance(data, list):
        raise ValueError("JSON 数据格式不正确。")
    return data


def _read_jsonl(path: str) -> list[dict]:
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records
