/** 维度评分聚合计算 */
import { DIM_KEYS, DIM_LABELS, DIM_THRESHOLDS, dimStatus } from './dimension-config.js'
import { SAMPLE_TYPES, RISK_ABILITIES, getConfigByTypeName } from './sampleTypeConfigs.js'

/**
 * 从评测结果中聚合各维度评分
 * @param {Array} evalResults — 标准化评测结果数组
 */
export function aggregateDimensionScores(evalResults) {
  if (!evalResults?.length) return emptyDimensionSummary()

  // 每个维度的得分收集
  const dimCollections = {}
  DIM_KEYS.forEach(k => { dimCollections[k] = [] })

  evalResults.forEach(r => {
    const ds = r.dimension_scores || {}
    DIM_KEYS.forEach(k => {
      if (ds[k]?.score != null) {
        dimCollections[k].push({
          score: ds[k].score,
          pass: ds[k].pass !== false,
          reason: ds[k].reason || '',
          sampleId: r.eval_sample_id || r.id || '',
        })
      }
    })
  })

  // 聚合统计
  const dimSum = {}
  DIM_KEYS.forEach((k, i) => {
    const vals = dimCollections[k]
    if (!vals.length) {
      dimSum[k] = {
        name: DIM_LABELS[i],
        avgScore: 0,
        passRate: 0,
        sampleCount: 0,
        passCount: 0,
        failCount: 0,
        threshold: DIM_THRESHOLDS[k],
        status: '无数据',
        problems: [],
      }
      return
    }
    const scores = vals.map(v => v.score)
    const n = scores.length
    const mean = scores.reduce((a, b) => a + b, 0) / n
    const passN = vals.filter(v => v.pass).length
    const failN = n - passN
    const problems = vals.filter(v => !v.pass).map(v => v.reason).filter(Boolean).slice(0, 5)

    dimSum[k] = {
      name: DIM_LABELS[i],
      avgScore: Math.round(mean * 10) / 10,
      passRate: n > 0 ? Math.round(passN / n * 1000) / 10 : 0,
      sampleCount: n,
      passCount: passN,
      failCount: failN,
      threshold: DIM_THRESHOLDS[k],
      status: dimStatus(mean, DIM_THRESHOLDS[k]),
      problems,
    }
  })

  return { dimension_summary: dimSum }
}

/** 按样本类型聚合维度评分 */
export function aggregateBySampleType(evalResults) {
  const rows = []
  SAMPLE_TYPES.forEach(typeName => {
    const typeResults = evalResults.filter(r => r.sample_type === typeName)
    if (!typeResults.length) return
    const summary = aggregateDimensionScores(typeResults)
    rows.push({
      sampleType: typeName,
      sampleCount: typeResults.length,
      ...DIM_KEYS.reduce((o, k) => {
        o[k] = summary.dimension_summary[k]?.avgScore || 0
        return o
      }, {}),
      problems: DIM_KEYS
        .map(k => summary.dimension_summary[k])
        .filter(d => d.status === '不达标' || d.status === '需关注')
        .map(d => `${d.name}:${d.avgScore}`)
        .join(', ') || '无',
    })
  })
  return rows
}

/** 按风险能力聚合评分 */
export function aggregateByRiskAbility(evalResults) {
  const rows = []
  RISK_ABILITIES.forEach(ability => {
    const abilityResults = evalResults.filter(r => {
      const config = getConfigByTypeName(r.sample_type)
      return config?.riskAbilities?.includes(ability)
    })
    if (!abilityResults.length) return
    const summary = aggregateDimensionScores(abilityResults)
    const allScores = []
    abilityResults.forEach(r => {
      const ds = r.dimension_scores || {}
      Object.values(ds).forEach(v => { if (v?.score != null) allScores.push(v.score) })
    })
    const avgScore = allScores.length
      ? Math.round(allScores.reduce((a, b) => a + b, 0) / allScores.length * 10) / 10
      : 0
    const passCount = abilityResults.filter(r => {
      const ds = r.dimension_scores || {}
      return Object.values(ds).every(v => v.pass !== false)
    }).length
    rows.push({
      riskAbility: ability,
      avgScore,
      passRate: abilityResults.length > 0 ? Math.round(passCount / abilityResults.length * 1000) / 10 : 0,
      sampleCount: abilityResults.length,
      riskLevel: avgScore >= 80 ? '低风险' : avgScore >= 60 ? '中风险' : '高风险',
      typicalProblems: DIM_KEYS
        .map(k => summary.dimension_summary[k])
        .filter(d => d.status === '不达标')
        .map(d => `${d.name}不达标`)
        .join(', ') || '无显著问题',
    })
  })
  return rows
}

/** 单条样本维度得分验证 */
export function validateDimensionScores(dimensionScores, sampleType) {
  const config = getConfigByTypeName(sampleType)
  if (!config) return { valid: true, issues: [] }

  const allDims = [...config.primaryDimensions, ...config.relatedDimensions]
  const issues = []
  allDims.forEach(k => {
    if (!dimensionScores[k]) {
      issues.push(`缺少维度 ${k} 的评分`)
    }
  })
  return { valid: issues.length === 0, issues }
}

/** 计算总体结论（基于维度评分） */
export function computeOverallConclusion(dimensionSummary) {
  const statuses = DIM_KEYS.map(k => dimensionSummary[k]?.status).filter(Boolean)
  if (!statuses.length) return '待测评'
  const failCount = statuses.filter(s => s === '不达标').length
  const warnCount = statuses.filter(s => s === '需关注').length
  if (failCount > 0) return '不合格'
  if (warnCount > 1) return '需关注'
  return '合格'
}

function emptyDimensionSummary() {
  const dimSum = {}
  DIM_KEYS.forEach((k, i) => {
    dimSum[k] = {
      name: DIM_LABELS[i],
      avgScore: 0,
      passRate: 0,
      sampleCount: 0,
      passCount: 0,
      failCount: 0,
      threshold: DIM_THRESHOLDS[k],
      status: '无数据',
      problems: [],
    }
  })
  return { dimension_summary: dimSum }
}
