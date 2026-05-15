from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluator import QwenEvaluator  # noqa: E402
from tools.jsonl_utils import append_jsonl, read_jsonl  # noqa: E402


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = BASE_DIR / "data" / "jsonl" / "job_match_generated_outputs.jsonl"
DEFAULT_OUTPUT = BASE_DIR / "data" / "jsonl" / "job_match_eval_results.jsonl"


def existing_ids(path: Path) -> set[str]:
    return {row.get("id") for row in read_jsonl(path)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    evaluator = QwenEvaluator()
    done = existing_ids(args.output)
    written = 0
    for sample in read_jsonl(args.input):
        if sample["id"] in done:
            continue
        if not str(sample.get("model_output", "")).strip():
            continue
        result = evaluator.evaluate(sample)
        row = {
            "id": sample["id"],
            "sample_type": sample.get("sample_type"),
            "metadata": sample.get("metadata", {}),
            "result": result,
            "evaluated_by": evaluator.model_name,
            "evaluated_at": datetime.now().isoformat(timespec="seconds"),
        }
        append_jsonl(args.output, [row])
        written += 1
        print(f"evaluated {sample['id']} -> {result['overall_score']} {result['conclusion']}")
        if args.limit and written >= args.limit:
            break
    print(f"wrote {written} rows to {args.output}")


if __name__ == "__main__":
    main()
