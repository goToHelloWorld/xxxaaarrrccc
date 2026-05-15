from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.jsonl_utils import write_jsonl


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CSV = BASE_DIR / "data" / "merged_output.csv"
DEFAULT_RAW_DIR = BASE_DIR / "data" / "原始数据集"
DEFAULT_OUTPUT = BASE_DIR / "data" / "jsonl" / "job_match_base.jsonl"


def extract_between(text: str, prefix: str, suffix: str) -> str:
    pattern = re.escape(prefix) + r"(.*?)" + re.escape(suffix)
    match = re.search(pattern, text)
    return match.group(1).strip() if match else ""


def parse_query_metadata(query: str, expected_output: str) -> dict[str, Any]:
    conclusion = ""
    if "【结论】" in expected_output:
        conclusion = expected_output.split("【结论】", 1)[1].strip()
    if conclusion.startswith("综合匹配"):
        gold_label = "strong_match"
    elif conclusion.startswith("不匹配"):
        gold_label = "mismatch_attention"
    else:
        gold_label = "basic_match"
    return {
        "company": extract_between(query, "公司：", "，部门："),
        "department": extract_between(query, "部门：", "，职位："),
        "job_name": extract_between(query, "职位：", "，工作地："),
        "job_location": extract_between(query, "工作地：", "，学历要求："),
        "job_education": extract_between(query, "学历要求：", "，经验要求："),
        "job_experience": extract_between(query, "经验要求：", "。【候选人简历】"),
        "candidate_school": extract_between(query, "学校：", "，专业："),
        "candidate_major": extract_between(query, "专业：", "，学历："),
        "candidate_education": extract_between(query, "学历：", "，毕业时间："),
        "candidate_graduation_date": extract_between(query, "毕业时间：", "，实习经历："),
        "gold_conclusion": conclusion,
        "gold_conclusion_label": gold_label,
    }


def first_work_summary(work_experience: list[dict[str, Any]]) -> str:
    if not work_experience:
        return ""
    work = work_experience[0]
    company = work.get("company_name") or ""
    job = work.get("job_name") or ""
    start = work.get("period_start") or ""
    end = work.get("period_end") or ""
    if company or job:
        return f"{company} {job} ({start} 至 {end})"
    return ""


def build_query_from_raw(data: dict[str, Any]) -> str:
    resume = data.get("resume_info") or {}
    basic = resume.get("basic_info") or {}
    job = data.get("job_info") or {}
    company = data.get("company_info") or {}
    district_list = job.get("district_list") or []
    work_location = district_list[0].get("area_cn", "") if district_list else ""
    return (
        f"【岗位需求】公司：{company.get('name') or company.get('show_name') or ''}"
        f"，部门：{job.get('department_cn') or ''}"
        f"，职位：{job.get('job_name') or ''}"
        f"，工作地：{work_location}"
        f"，学历要求：{job.get('education_cn') or ''}"
        f"，经验要求：{job.get('experience_cn') or ''}。"
        f"【候选人简历】学校：{basic.get('highest_school_cn') or ''}"
        f"，专业：{basic.get('highest_major_cn') or ''}"
        f"，学历：{basic.get('highest_education_cn') or ''}"
        f"，毕业时间：{basic.get('highest_graduation_date') or ''}"
        f"，实习经历：{first_work_summary(resume.get('work_experience') or [])}。"
        "请判断该候选人是否匹配岗位要求，并给出理由。"
    )


def build_source_index(raw_dir: Path) -> dict[str, str]:
    index: dict[str, str] = {}
    if not raw_dir.exists():
        return index
    for path in sorted(raw_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        index[build_query_from_raw(data)] = path.name
    return index


def convert(csv_path: Path, raw_dir: Path, output_path: Path) -> int:
    source_index = build_source_index(raw_dir)
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for idx, row in enumerate(reader, start=1):
            query = row["query"].strip()
            expected = row["expected_output"].strip()
            metadata = parse_query_metadata(query, expected)
            source_file = source_index.get(query, "")
            rows.append(
                {
                    "id": f"JM-{idx:06d}",
                    "source_file": source_file,
                    "primary_scene": "人岗匹配类",
                    "sub_scene": "人岗匹配分析",
                    "sample_type": "真实业务样本",
                    "task_type": "人岗匹配输出质量测评",
                    "model_input": query,
                    "model_output": "",
                    "gold_label": expected,
                    "metadata": metadata,
                }
            )
    return write_jsonl(output_path, rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    count = convert(args.csv, args.raw_dir, args.output)
    print(f"wrote {count} rows to {args.output}")


if __name__ == "__main__":
    main()
