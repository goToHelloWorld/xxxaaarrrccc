/** Phase1 单维度数据集导出 */

const EXPORT_FIELDS = [
  '序号', '样本编号', '来源简历编号', '主测维度编号', '主测维度',
  '被测模型输入', '参考标准输出', '控制变量说明', '输入改造说明',
  '构造方式', '评分重点', '合格标准', '预期风险点',
  '对照样本编号', '是否改造输入',
  '被测模型输出', '评分结果', '得分', '问题说明',
]

function downloadFile(content, filename, mimeType) {
  const blob = new Blob(['﻿' + content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

export function exportCSV(samples, filename = 'phase1_single_dim_dataset.csv') {
  const headers = EXPORT_FIELDS
  const lines = [headers.join(',')]
  for (const s of samples) {
    const row = headers.map(h => {
      const v = s[h] || ''
      const escaped = String(v).replace(/"/g, '""')
      return `"${escaped}"`
    })
    lines.push(row.join(','))
  }
  downloadFile(lines.join('\n'), filename, 'text/csv;charset=utf-8')
}

export function exportJSON(samples, filename = 'phase1_single_dim_dataset.json') {
  const content = JSON.stringify(samples, null, 2)
  downloadFile(content, filename, 'application/json')
}

export function exportExcelData(samples) {
  // 返回可用于后端生成 Excel 的数据结构
  return {
    filename: '第一期单维度控制变量测评集.xlsx',
    sheetName: '一期数据集',
    fields: EXPORT_FIELDS,
    samples,
  }
}
