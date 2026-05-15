"""
导出器 — 生成多 Sheet Excel / CSV / JSON 输出
所有表头必须是中文。
"""

import io
import json
import csv

from .models import SourceResume, Phase1Sample
from .dimensions import PHASE1_DIMENSIONS


def export_to_excel(result: dict) -> io.BytesIO:
    """
    导出为多 Sheet Excel 文件。
    返回 BytesIO 对象，供 HTTP 响应流式下载。
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        raise ImportError("需要安装 openpyxl: pip install openpyxl")

    wb = Workbook()

    # 样式定义
    header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    header_font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
    cell_font = Font(name="微软雅黑", size=10)
    wrap_alignment = Alignment(wrap_text=True, vertical="top")
    thin_border = Border(
        left=Side(style="thin", color="E2E8F0"),
        right=Side(style="thin", color="E2E8F0"),
        top=Side(style="thin", color="E2E8F0"),
        bottom=Side(style="thin", color="E2E8F0"),
    )

    def write_sheet(ws, headers: list[str], rows: list[list], col_widths: dict = None):
        """写入表头和数据，应用样式"""
        for ci, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=ci, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

        for ri, row in enumerate(rows, 2):
            for ci, val in enumerate(row, 1):
                cell = ws.cell(row=ri, column=ci, value=val)
                cell.font = cell_font
                cell.alignment = wrap_alignment
                cell.border = thin_border

        # 列宽
        for ci, h in enumerate(headers, 1):
            if col_widths and h in col_widths:
                ws.column_dimensions[ws.cell(row=1, column=ci).column_letter].width = col_widths[h]
            else:
                ws.column_dimensions[ws.cell(row=1, column=ci).column_letter].width = min(len(h) * 2.5, 40)

        # 冻结首行
        ws.freeze_panes = "A2"

    # ── Sheet 1: README ──────────────────────────────
    ws1 = wb.active
    ws1.title = "README"
    readme_data = [
        ["人岗匹配第一期测评数据集处理系统"],
        [""],
        ["数据集名称", result.get("name", "")],
        ["创建时间", result.get("created_at", "")],
        [""],
        ["统计项", "数值"],
        ["原始样本总数", str(result.get("raw_count", 0))],
        ["标准化简历数", str(result.get("resume_count", 0))],
        ["基础简历池数量", str(result.get("pool_count", 0))],
        ["生成样本总数", str(result.get("sample_count", 0))],
        ["覆盖维度", "16 个 (D1-D16)"],
        ["覆盖简历层级", "3 个 (实习生/应届生、初级/中级、高级/专家)"],
        [""],
        ["说明", "本数据集按照单维度控制变量法生成，每条样本只主测一个测评维度，每个维度只改变一个目标变量。"],
        ["", "被测模型输出和评分结果初始为空，需使用被测模型进行推理后填入。"]]
    write_sheet(ws1, ["项目", "内容"], readme_data)
    ws1.column_dimensions['A'].width = 25
    ws1.column_dimensions['B'].width = 80

    # ── Sheet 2: 原始数据分类结果 ────────────────────
    ws2 = wb.create_sheet("原始数据分类结果")
    classified = result.get("classified", {})
    class_rows = []
    for level, resumes in classified.items():
        for r in resumes:
            class_rows.append([
                r.原始简历编号, r.原始样本编号, level,
                r.学校, r.专业, r.学历, r.工作年限,
                str(r.工作项目数量),
                r.分类依据, ", ".join(r.命中关键词) if r.命中关键词 else "",
                r.分类置信度, r.是否需要人工复核,
            ])
    class_headers = [
        "原始简历编号", "原始样本编号", "简历层级",
        "学校", "专业", "学历", "工作年限",
        "工作项目数量", "分类依据", "命中关键词",
        "分类置信度", "是否需要人工复核",
    ]
    write_sheet(ws2, class_headers, class_rows)

    # ── Sheet 3: 30条基础简历池 ──────────────────────
    ws3 = wb.create_sheet("30条基础简历池")
    pool = result.get("selected_pool", [])
    pool_rows = []
    for r in pool:
        pool_rows.append([
            r.原始简历编号, r.原始样本编号, r.简历层级,
            r.学校, r.专业, r.学历, r.毕业时间,
            r.求职意向, r.意向城市, r.工作年限,
            str(r.工作项目数量), r.技能工具,
            r.分类依据, ", ".join(r.命中关键词) if r.命中关键词 else "",
            r.分类置信度, r.是否需要人工复核, r.隐私脱敏状态,
            str(round(r.质量评分, 1)),
        ])
    pool_headers = [
        "原始简历编号", "原始样本编号", "简历层级",
        "学校", "专业", "学历", "毕业时间",
        "求职意向", "意向城市", "工作年限",
        "工作项目数量", "技能工具",
        "分类依据", "命中关键词",
        "分类置信度", "是否需要人工复核", "隐私脱敏状态",
        "质量评分",
    ]
    write_sheet(ws3, pool_headers, pool_rows)

    # ── Sheet 4: 一期480条测评样本 ────────────────────
    ws4 = wb.create_sheet("一期480条测评样本")
    samples = result.get("generated_samples", [])
    sample_rows = []
    for s in samples:
        sample_rows.append([
            s.样本编号, s.原始简历编号, s.原始样本编号, s.简历层级,
            s.维度编号, s.测评维度,
            s.被测模型输入, s.参考标准输出,
            s.评分重点, s.输入构造方式, s.输入改造说明, s.控制变量说明,
            s.是否改造输入, s.是否需要人工复核,
            s.被测模型输出, s.评分结果,
            str(s.得分) if s.得分 is not None else "", s.问题说明,
        ])
    col_widths = {
        "被测模型输入": 60,
        "参考标准输出": 60,
        "输入改造说明": 40,
        "控制变量说明": 40,
        "评分重点": 30,
        "输入构造方式": 30,
        "问题说明": 30,
    }
    write_sheet(ws4, Phase1Sample.default_fields(), sample_rows, col_widths)

    # ── Sheet 5: 维度说明 ────────────────────────────
    ws5 = wb.create_sheet("维度说明")
    dim_headers = ["维度编号", "测评维度", "描述", "是否改造输入", "改造目标", "构造方式", "评分重点", "合格标准", "预期风险点"]
    dim_rows = []
    for d in PHASE1_DIMENSIONS:
        dim_rows.append([
            d["维度编号"], d["测评维度"], d["描述"],
            "是" if d["是否改造输入"] else "否",
            d["改造目标"] or "无",
            d["构造方式"], d["评分重点"],
            d["合格标准"], d["预期风险点"],
        ])
    write_sheet(ws5, dim_headers, dim_rows)

    # ── Sheet 6: 字段说明 ────────────────────────────
    ws6 = wb.create_sheet("字段说明")
    field_descriptions = [
        ["样本编号", "唯一标识每条测评样本，格式: {简历编号}-D{维度编号}"],
        ["原始简历编号", "来源基础简历的唯一编号"],
        ["原始样本编号", "原始导入数据中的样本编号"],
        ["简历层级", "简历分类层级: 实习生/应届生 | 初级/中级 | 高级/专家"],
        ["测评阶段", "固定为「第一期」"],
        ["维度编号", "D1-D16，对应16个测评维度"],
        ["测评维度", "维度中文名称"],
        ["被测模型输入", "发送给被测模型的完整输入文本"],
        ["参考标准输出", "该维度预期的标准输出（用于评分对比）"],
        ["评分重点", "该维度评分的关注重点"],
        ["输入构造方式", "该维度样本的输入构造方法说明"],
        ["输入改造说明", "对原始输入做了哪些改造的详细说明"],
        ["控制变量说明", "该维度的控制变量设计说明"],
        ["是否改造输入", "是/否，标识该维度是否修改了输入"],
        ["是否需要人工复核", "是/否"],
        ["被测模型输出", "被测模型的实际输出（初始为空，由测评人员填入或模型推理生成）"],
        ["评分结果", "评分结果（初始为空）"],
        ["得分", "数值评分"],
        ["问题说明", "评分过程中发现的问题记录"],
    ]
    write_sheet(ws6, ["字段", "说明"], field_descriptions)
    ws6.column_dimensions['A'].width = 20
    ws6.column_dimensions['B'].width = 80

    # ── Sheet 7: 分类规则说明 ─────────────────────────
    ws7 = wb.create_sheet("分类规则说明")
    rule_rows = [
        ["简历层级", "分类依据", "评分规则"],
        ["实习生/应届生", "总分 ≤ 35", "工作年限0-1年，以实习/课程/校园项目为主；命中'应届''实习''校园'等关键词"],
        ["初级/中级", "总分 36-65", "工作年限1-5年，有明确岗位经历；命中'工程师''专员''2年'等关键词"],
        ["高级/专家", "总分 ≥ 66", "工作年限5年以上，有主导/管理/架构经验；命中'高级''专家''负责人'等关键词"],
        ["", "", "评分 = 工作年限(40分) + 学历(30分) + 项目复杂度(30分) + 关键词加权(+/-)"],
        ["", "", "置信度: 边界分数区间或关键词跨类冲突 → 低; 工作年限未知 → 中; 明确区间 → 高"],
    ]
    write_sheet(ws7, ["项目", "说明", "规则"], rule_rows)
    ws7.column_dimensions['A'].width = 15
    ws7.column_dimensions['B'].width = 40
    ws7.column_dimensions['C'].width = 60

    # ── Sheet 8: 生成统计 ────────────────────────────
    ws8 = wb.create_sheet("生成统计")
    stats = result.get("stats", {})
    gen_stats = result.get("gen_stats", {})
    stat_rows = [
        ["指标", "数值"],
        ["基础简历总数", str(gen_stats.get("基础简历数量", ""))],
        ["覆盖层级", str(gen_stats.get("覆盖简历层级", ""))],
        ["覆盖维度", str(gen_stats.get("覆盖维度", ""))],
        ["每维度样本数", str(gen_stats.get("每个维度样本数", ""))],
        ["总样本数", str(gen_stats.get("总样本数", ""))],
        ["需人工复核数", str(gen_stats.get("需人工复核数", ""))],
    ]
    # 各层级分布
    level_stats = gen_stats.get("各层级样本数", {})
    for level, count in level_stats.items():
        stat_rows.append([f"  └ {level}", str(count)])
    # 各维度分布
    dim_stats = gen_stats.get("各维度样本数", {})
    for dim, count in sorted(dim_stats.items()):
        stat_rows.append([f"  {dim}", str(count)])

    write_sheet(ws8, ["统计项", "值"], stat_rows)
    ws8.column_dimensions['A'].width = 30
    ws8.column_dimensions['B'].width = 15

    # 保存到 BytesIO
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def export_to_csv(samples: list[Phase1Sample]) -> io.StringIO:
    """导出为 CSV 字符串"""
    output = io.StringIO()
    fields = Phase1Sample.default_fields()
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for s in samples:
        d = s.to_dict()
        # 处理列表字段
        for k, v in d.items():
            if isinstance(v, list):
                d[k] = ", ".join(str(x) for x in v)
        writer.writerow(d)
    output.seek(0)
    return output


def export_to_json(data: dict) -> str:
    """导出为 JSON 字符串"""
    def _serialize(obj):
        if hasattr(obj, "to_dict"):
            return obj.to_dict()
        if isinstance(obj, list):
            return [_serialize(item) for item in obj]
        return str(obj)

    return json.dumps(_serialize(data), ensure_ascii=False, indent=2, default=str)
