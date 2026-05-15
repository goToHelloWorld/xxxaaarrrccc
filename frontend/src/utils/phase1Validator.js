/** Phase1 单维度数据集校验 */

const D1_TO_D16 = [
  'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8',
  'D9', 'D10', 'D11', 'D12', 'D13', 'D14', 'D15', 'D16',
]

const REQUIRED_FIELDS = [
  '样本编号', '来源简历编号', '主测维度编号', '主测维度',
  '被测模型输入', '参考标准输出', '评分重点',
]

export function validatePhase1Dataset(samples) {
  const errors = []
  const warnings = []

  if (!Array.isArray(samples) || samples.length === 0) {
    errors.push('未能读取到任何样本数据')
    return { valid: false, errors, warnings }
  }

  // 1. 是否 16 条
  if (samples.length !== 16) {
    errors.push(`样本数量应为 16 条，当前为 ${samples.length} 条`)
  }

  // 2. D1-D16 覆盖
  const dimIds = samples.map(s => s['主测维度编号'] || '')
  const missing = D1_TO_D16.filter(d => !dimIds.includes(d))
  if (missing.length > 0) {
    errors.push(`缺少维度: ${missing.join(', ')}`)
  }

  // 3. 每个维度 1 条
  const dimCount = {}
  dimIds.forEach(d => { dimCount[d] = (dimCount[d] || 0) + 1 })
  const dupDims = Object.entries(dimCount).filter(([, c]) => c > 1)
  if (dupDims.length > 0) {
    errors.push(`维度不唯一: ${dupDims.map(([d, c]) => `${d}(${c}条)`).join(', ')}`)
  }

  // 4. 重复样本编号
  const sampleIds = samples.map(s => s['样本编号'] || '')
  const dupIds = sampleIds.filter((id, i) => sampleIds.indexOf(id) !== i)
  if (dupIds.length > 0) {
    errors.push(`重复样本编号: ${[...new Set(dupIds)].join(', ')}`)
  }

  // 5. 必填字段
  for (const s of samples) {
    for (const f of REQUIRED_FIELDS) {
      if (!s[f] || !String(s[f]).trim()) {
        errors.push(`${s['样本编号'] || '?'} 缺少「${f}」`)
      }
    }
  }

  // 6. 允许为空的字段（不报错）
  const emptyOutput = samples.filter(s => !s['被测模型输出'] || !String(s['被测模型输出']).trim())
  if (emptyOutput.length > 0) {
    warnings.push(`${emptyOutput.length} 条样本「被测模型输出」为空（允许）`)
  }

  const emptyScore = samples.filter(s => !s['评分结果'] || !String(s['评分结果']).trim())
  if (emptyScore.length > 0) {
    warnings.push(`${emptyScore.length} 条样本「评分结果」为空（允许）`)
  }

  return {
    valid: errors.length === 0,
    errors,
    warnings,
    summary: {
      total: samples.length,
      dimensionCount: new Set(dimIds).size,
      missingDimensions: missing,
    },
  }
}

export { D1_TO_D16 }
