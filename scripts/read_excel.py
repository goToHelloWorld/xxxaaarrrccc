import openpyxl, json

out_lines = []

wb = openpyxl.load_workbook(r'D:\LLM_demo\data\人岗匹配模型第一期单维度测评数据集_16条.xlsx')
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
ws = wb['一期数据集']
headers = [str(c.value) if c.value else '' for c in next(ws.iter_rows(min_row=1, max_row=1))]
out_lines.append('\n\n=== Headers (一期数据集) ===')
for i, h in enumerate(headers):
    out_lines.append(f'  [{i}] {h}')

# All data rows as JSON
out_lines.append('\n=== All 16 Data Rows (JSON) ===')
rows_data = []
for row in ws.iter_rows(min_row=2, max_row=17, values_only=True):
    row_dict = {}
    for i, v in enumerate(row):
        row_dict[headers[i]] = str(v) if v is not None else ''
    rows_data.append(row_dict)
out_lines.append(json.dumps(rows_data, ensure_ascii=False, indent=2))

with open('D:/LLM_demo/scripts/excel_output.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines))

print('Done - written to excel_output.txt')
print(f'Rows parsed: {len(rows_data)}')
