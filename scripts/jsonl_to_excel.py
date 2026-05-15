import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

src = sys.argv[1] if len(sys.argv) > 1 else r'D:\LLM_demo\data\jsonl\generated_dataset_DATASET-20260511-238.jsonl'
dst = src.replace('.jsonl', '.xlsx')

records = []
with open(src, 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line:
            records.append(json.loads(line))

wb = Workbook()
ws = wb.active
ws.title = '测评数据集'

cols = [
    ('eval_sample_id', '评测样本ID'),
    ('candidate_sample_id', '候选样本ID'),
    ('source_sample_id', '来源样本ID'),
    ('sample_type', '样本类型'),
    ('primary_dimension', '主测维度'),
    ('related_dimensions', '关联维度'),
    ('risk_ability', '风险能力'),
    ('scoring_rule', '判分规则'),
    ('query', '模型输入'),
    ('expected_output', '期望输出'),
    ('is_augmented', '是否增强'),
    ('is_high_risk', '是否高风险'),
    ('augmentation_method', '增强方法'),
    ('generation_method', '生成方式'),
    ('status', '状态'),
    ('review_status', '复核状态'),
    ('created_at', '创建时间'),
]

header_font = Font(name='微软雅黑', bold=True, size=11, color='FFFFFF')
header_fill = PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid')
header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
thin_border = Border(
    left=Side(style='thin', color='D1D5DB'),
    right=Side(style='thin', color='D1D5DB'),
    top=Side(style='thin', color='D1D5DB'),
    bottom=Side(style='thin', color='D1D5DB'),
)
cell_align = Alignment(vertical='center', wrap_text=True)
cell_font = Font(name='微软雅黑', size=10)

for ci, (_, label) in enumerate(cols, 1):
    cell = ws.cell(row=1, column=ci, value=label)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = header_align
    cell.border = thin_border

for ri, rec in enumerate(records, 2):
    for ci, (key, _) in enumerate(cols, 1):
        val = rec.get(key, '')
        if isinstance(val, list):
            val = '、'.join(val)
        elif isinstance(val, bool):
            val = '是' if val else '否'
        cell = ws.cell(row=ri, column=ci, value=val)
        cell.font = cell_font
        cell.alignment = cell_align
        cell.border = thin_border

widths = [16, 16, 16, 14, 10, 24, 10, 44, 60, 60, 10, 10, 12, 14, 10, 10, 22]
for ci, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(ci)].width = w

ws.freeze_panes = 'A2'
ws.auto_filter.ref = f'A1:{get_column_letter(len(cols))}{len(records) + 1}'
for ri in range(2, len(records) + 2):
    ws.row_dimensions[ri].height = 60
ws.row_dimensions[1].height = 30

wb.save(dst)
print(f'Done: {dst}')
print(f'Records: {len(records)}')
