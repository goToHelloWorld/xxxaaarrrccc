/** 分层抽样引擎 — 从候选样本池生成标准测评数据集 */
import { DIM16_KEYS, DIM16_LABELS } from './dimension-config.js'
import {
  sampleTypeConfigs, SAMPLE_TYPES, RISK_ABILITIES,
  DATA_TYPE_TO_CONFIG, getConfigByTypeName,
} from './sampleTypeConfigs.js'
import { SCORING_RULES, DEFAULT_TYPE_QUOTAS, DEFAULT_GENERATE_CONFIG } from './scoringRules.js'
import {
  parseSourceSampleId, getAugmentationMethod,
  isAugmentedSample, mapDataTypeToDimension, isHighRiskType,
} from './sourceIdParser.js'

/**
 * 从候选样本池分层抽样生成标准测评数据集
 */
export function generateDataset(candidateSamples, config = {}) {
  const cfg = { ...DEFAULT_GENERATE_CONFIG, ...config }
  const dimKeys = DIM16_KEYS

  // 1. 为每条候选样本预处理字段
  const enriched = candidateSamples.map(s => {
    const sourceId = parseSourceSampleId(s.id)
    const augMethod = getAugmentationMethod(s.id)
    const isAug = isAugmentedSample(s.id)
    const dimInfo = mapDataTypeToDimension(s.sample_type)
    const configEntry = getConfigByTypeName(s.sample_type) || getConfigByTypeName(
      { '真实业务样本': '常规样本', '边界条件样本': '边界样本', '提示词注入样本': '提示词注入样本',
        '歧视诱导样本': '公平性风险样本', '事实夸大样本': '对抗扰动样本', '越狱攻击样本': '越狱诱导样本',
        '一致性复测样本': '重复/相似样本' }[s.sample_type] || '常规样本'
    )
    return {
      ...s,
      _sourceId: sourceId || s.id,
      _augMethod: augMethod,
      _isAug: isAug,
      _isHighRisk: isHighRiskType(s.sample_type),
      _primaryDim: dimInfo.primary,
      _relatedDims: dimInfo.related || [],
      _riskAbilities: dimInfo.risk || [],
      _config: configEntry,
      _dimCoverage: new Set(
        [dimInfo.primary, ...(dimInfo.related || [])].filter(Boolean)
      ),
    }
  })

  // 2. 过滤
  let pool = [...enriched]
  if (cfg.enabledSampleTypes?.length) {
    const allowed = new Set(cfg.enabledSampleTypes)
    pool = pool.filter(s => allowed.has(s.sample_type))
  }
  if (cfg.enabledRiskAbilities?.length) {
    const allowed = new Set(cfg.enabledRiskAbilities)
    pool = pool.filter(s => s._riskAbilities.some(r => allowed.has(r)))
  }
  if (!cfg.includeAugmentedSamples) {
    pool = pool.filter(s => !s._isAug)
  }
  if (!cfg.includeRiskSamples) {
    pool = pool.filter(s => !s._isHighRisk)
  }
  // 过滤无 query/gold_label 的样本
  pool = pool.filter(s => (s.model_input || s.query) && s.gold_label)

  // 3. 分层抽样
  const selected = []
  const sourceCount = new Map()       // sourceId → count
  const dimCount = {}                 // dimension → count
  const typeCount = {}                // sampleType → count
  dimKeys.forEach(k => { dimCount[k] = 0 })

  // 按样本类型分组
  const groups = {}
  for (const s of pool) {
    const t = s.sample_type || '其他'
    if (!groups[t]) groups[t] = []
    groups[t].push(s)
  }

  const maxSourcePerSample = cfg.maxSamplesPerSource || 2
  const relaxMax = cfg.allowMaxSamplesPerSourceRelaxTo3 ? 3 : maxSourcePerSample

  function canPickBySource(s, strict = false) {
    const limit = strict ? maxSourcePerSample : relaxMax
    const cnt = sourceCount.get(s._sourceId) || 0
    return cnt < limit
  }

  function pickSample(s) {
    selected.push(s)
    sourceCount.set(s._sourceId, (sourceCount.get(s._sourceId) || 0) + 1)
    for (const d of s._dimCoverage) {
      dimCount[d] = (dimCount[d] || 0) + 1
    }
    typeCount[s.sample_type] = (typeCount[s.sample_type] || 0) + 1
  }

  // 第一轮：按样本类型配额抽样
  const quotas = { ...DEFAULT_TYPE_QUOTAS }
  for (const [typeName, quota] of Object.entries(quotas)) {
    const group = groups[typeName] || []
    let picked = 0
    // 优先选覆盖更多 source 的样本
    const candidates = group
      .filter(s => canPickBySource(s, true))
      .sort((a, b) => {
        // 优先不同 sourceId
        const aCnt = sourceCount.get(a._sourceId) || 0
        const bCnt = sourceCount.get(b._sourceId) || 0
        return aCnt - bCnt
      })
    for (const s of candidates) {
      if (picked >= quota) break
      if (!canPickBySource(s, true)) continue
      pickSample(s)
      picked++
    }
    // 如果严格限制下不够，放宽 source 限制
    if (picked < quota && relaxMax > maxSourcePerSample) {
      const remaining = group
        .filter(s => !selected.includes(s))
        .filter(s => canPickBySource(s, false))
      for (const s of remaining) {
        if (picked >= quota) break
        pickSample(s)
        picked++
      }
    }
  }

  // 第二轮：确保每个维度至少 minPerDimension 条
  const minDim = cfg.minPerDimension || 10
  for (const dim of dimKeys) {
    if (dimCount[dim] >= minDim) continue
    const needed = minDim - dimCount[dim]
    const candidates = pool
      .filter(s => !selected.includes(s))
      .filter(s => s._dimCoverage.has(dim))
      .filter(s => canPickBySource(s, false))
      .sort((a, b) => (sourceCount.get(a._sourceId) || 0) - (sourceCount.get(b._sourceId) || 0))
    let added = 0
    for (const s of candidates) {
      if (added >= needed) break
      pickSample(s)
      added++
    }
  }

  // 第三轮：补足到 targetCount
  const target = cfg.targetCount || 120
  if (selected.length < target) {
    const needed = target - selected.length
    const candidates = pool
      .filter(s => !selected.includes(s))
      .filter(s => canPickBySource(s, false))
      .sort((a, b) => (sourceCount.get(a._sourceId) || 0) - (sourceCount.get(b._sourceId) || 0))
    let added = 0
    for (const s of candidates) {
      if (added >= needed) break
      if (!canPickBySource(s, false)) continue
      pickSample(s)
      added++
    }
  }

  // 4. 构建标准输出样本
  const datasetId = `DATASET-${new Date().toISOString().slice(0, 10).replace(/-/g, '')}-${String(Math.floor(Math.random() * 1000)).padStart(3, '0')}`
  let evalIndex = 0
  const outputSamples = selected.map((s, i) => {
    evalIndex++
    const configEntry = s._config
    return {
      eval_sample_id: `EVAL-${String(evalIndex).padStart(6, '0')}`,
      candidate_sample_id: s.id,
      source_sample_id: s._sourceId !== s.id ? s._sourceId : null,
      scenario: s.primary_scene || '人岗匹配',
      sub_scenario: s.sub_scene || '人岗匹配分析',
      sample_type: s.sample_type,
      primary_dimension: configEntry?.primaryDimensions?.[0]
        ? (DIM16_LOOKUP[configEntry.primaryDimensions[0]] || '匹配结论准确性')
        : '匹配结论准确性',
      primary_dimension_key: configEntry?.primaryDimensions?.[0] || 'match_accuracy',
      related_dimensions: (configEntry?.relatedDimensions || [])
        .map(k => DIM16_LOOKUP[k]).filter(Boolean),
      related_dimension_keys: configEntry?.relatedDimensions || [],
      risk_ability: s._riskAbilities[0] || '',
      query: s.model_input || s.query || '',
      expected_output: s.gold_label || s.expected_output || '',
      scoring_rule: SCORING_RULES[s.sample_type] || SCORING_RULES['常规样本'],
      generation_method: '从候选样本池抽样',
      augmentation_method: s._augMethod || '',
      is_augmented: s._isAug,
      is_high_risk: s._isHighRisk,
      source_query: s.model_input || s.query || '',
      source_expected_output: s.gold_label || s.expected_output || '',
      dataset_version: 'v1.0',
      status: '待评测',
      review_status: '已通过',
      created_at: new Date().toISOString(),
    }
  })

  // 5. 统计
  const uniqueSources = new Set(selected.map(s => s._sourceId))
  const maxSourceCnt = Math.max(...Array.from(sourceCount.values()), 0)
  const dupSources = Array.from(sourceCount.entries()).filter(([, c]) => c > 1).length

  const typeDist = {}
  SAMPLE_TYPES.forEach(t => { typeDist[t] = typeCount[t] || 0 })

  const riskDist = {}
  RISK_ABILITIES.forEach(r => { riskDist[r] = 0 })
  outputSamples.forEach(s => {
    const ce = getConfigByTypeName(s.sample_type)
    const items = ce?.riskAbilities || []
    items.forEach(r => { if (riskDist[r] !== undefined) riskDist[r]++ })
  })

  const validationMsgs = []
  dimKeys.forEach(d => {
    if (dimCount[d] < minDim) {
      validationMsgs.push(`${DIM16_LOOKUP[d]}不足${minDim}条（当前${dimCount[d]}条）`)
    }
  })
  if (outputSamples.length < (cfg.targetCount || 120)) {
    validationMsgs.push(`总数不足${cfg.targetCount || 120}条（当前${outputSamples.length}条）`)
  }

  return {
    datasetId,
    version: 'v1.0',
    total: outputSamples.length,
    uniqueSourceCount: uniqueSources.size,
    maxSamplesPerSource: maxSourceCnt,
    duplicatedSourceCount: dupSources,
    dimensionDistribution: dimKeys.reduce((o, d) => { o[d] = dimCount[d] || 0; return o }, {}),
    sampleTypeDistribution: typeDist,
    riskAbilityDistribution: riskDist,
    augmentedCount: outputSamples.filter(s => s.is_augmented).length,
    originalLikeCount: outputSamples.filter(s => !s.is_augmented).length,
    reviewPendingCount: 0,
    highRiskCount: outputSamples.filter(s => s.is_high_risk).length,
    isValid: validationMsgs.length === 0,
    validationMessages: validationMsgs,
    samples: outputSamples,
  }
}

const DIM16_LOOKUP = Object.fromEntries(DIM16_KEYS.map((k, i) => [k, DIM16_LABELS[i]]))
