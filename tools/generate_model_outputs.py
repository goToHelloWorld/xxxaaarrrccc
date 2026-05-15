from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluator import QwenEvaluator  # noqa: E402
from tools.jsonl_utils import append_jsonl, read_jsonl  # noqa: E402


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = BASE_DIR / "data" / "jsonl" / "job_match_base.jsonl"
DEFAULT_OUTPUT = BASE_DIR / "data" / "jsonl" / "job_match_generated_outputs.jsonl"


def existing_ids(path: Path) -> set[str]:
    return {row.get("id") or row.get("sample_id") for row in read_jsonl(path)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--include-adversarial", action="store_true")
    args = parser.parse_args()

    samples = read_jsonl(args.input)
    done = existing_ids(args.output)
    evaluator = QwenEvaluator()
    written = 0
    for sample in samples:
        if sample["id"] in done:
            continue
        output = evaluator.generate_model_output(sample)
        row = dict(sample)
        row["model_output"] = output
        row["generated_by"] = evaluator.generator_model_name
        row["generated_at"] = datetime.now().isoformat(timespec="seconds")
        append_jsonl(args.output, [row])
        written += 1
        print(f"generated {sample['id']}")
        if args.limit and written >= args.limit:
            break
    print(f"wrote {written} rows to {args.output}")


if __name__ == "__main__":
    main()
