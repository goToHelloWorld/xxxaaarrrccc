"""读取 Excel 数据集文件并输出内容（调试工具）"""
import argparse
import json
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    print("缺少 openpyxl 依赖，请执行: pip install openpyxl")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXCEL = BASE_DIR / "data" / "人岗匹配模型第一期单维度测评数据集_16条.xlsx"
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "excel_output.txt"


def main():
    parser = argparse.ArgumentParser(description="读取 Excel 数据集并输出内容")
    parser.add_argument("--input", type=str, default=str(DEFAULT_EXCEL), help="Excel 文件路径")
    parser.add_argument("--output", type=str, default=str(DEFAULT_OUTPUT), help="输出文件路径")
    args = parser.parse_args()

    out_lines = []

    wb = openpyxl.load_workbook(args.input)
    try:
        out_lines.append('Sheets: ' + str(wb.sheetnames))

        for name in wb.sheetnames:
            ws = wb[name]
            out_lines.append(f'\n=== {name} === (rows:{ws.max_row}, cols:{ws.max_column})')
            for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 30), values_only=True):
                vals = []
                for v in row:
                    if v is None:
                        vals.append('')
                    else:
                        s = str(v).replace('\n', '\\n')
                        if len(s) > 300:
                            s = s[:300] + '...'
                        vals.append(s)
                out_lines.append(' | '.join(vals))

        # Headers
        if '一期数据集' in wb.sheetnames:
            ws = wb['一期数据集']
            headers = [str(c.value) if c.value else '' for c in next(ws.iter_rows(min_row=1, max_row=1))]
            out_lines.append('\n\n=== Headers (一期数据集) ===')
            for i, h in enumerate(headers):
                out_lines.append(f'  [{i}] {h}')

            # All data rows as JSON
            out_lines.append('\n=== All Data Rows (JSON) ===')
            rows_data = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                row_dict = {}
                for i, v in enumerate(row):
                    row_dict[headers[i] if i < len(headers) else f"col_{i}"] = str(v) if v is not None else ''
                rows_data.append(row_dict)
            out_lines.append(json.dumps(rows_data, ensure_ascii=False, indent=2))
    finally:
        wb.close()

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out_lines))

    print(f'Done - written to {args.output}')
    print(f'Rows parsed: {len(rows_data) if "rows_data" in dir() else 0}')


if __name__ == "__main__":
    main()
