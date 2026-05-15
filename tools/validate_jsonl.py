from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def validate(path: Path) -> None:
    count = 0
    sample_types: Counter[str] = Counter()
    required_sample_fields = ["id", "primary_scene", "sub_scene", "sample_type", "model_input", "gold_label"]
    required_result_fields = ["id", "result"]
    with path.open("r", encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            count += 1
            sample_types[row.get("sample_type", "")] += 1
            required = required_result_fields if "result" in row else required_sample_fields
            for field in required:
                if field not in row:
                    raise ValueError(f"{path}:{line_no} missing {field}")
    print(f"{path}: {count} rows")
    for name, value in sample_types.most_common():
        print(f"  {name}: {value}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.paths:
        validate(path)


if __name__ == "__main__":
    main()
