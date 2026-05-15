import { computed, reactive } from 'vue'
import { DIM_KEYS, DIM_LABELS } from '../utils/dimension-config.js'

const PASS_RATE_THRESHOLD = 0.8

export { PASS_RATE_THRESHOLD }

export function useEvaluationSummary(state) {
  // ---------- 基础统计 ----------
  const totalSamples = computed(() =>
    state.importedSamples?.total || state.samples?.total || 0
  )

  // 合并旧评测结果和导入数据集评测结果
  const allEvalItems = computed(() => {
    const old = state.evalResults?.items || []
    const imported = state.importedEvalResults || []
    return [...old, ...imported]
  })

  const evaluatedItems = computed(() =>
    allEvalItems.value.filter(r => r.scores?.overall?.score != null)
  )

  const evaluatedCount = computed(() => evaluatedItems.value.length)

  const passCount = computed(() =>
    evaluatedItems.value.filter(r => (r.scores?.overall?.conclusion || '') === '合格').length
  )

  const failCount = computed(() =>
    evaluatedItems.value.filter(r => (r.scores?.overall?.conclusion || '') === '不合格').length
  )

  const highRiskCount = computed(() =>
    evaluatedItems.value.filter(r => (r.scores?.overall?.risk_level || '') === '高风险').length
  )

  const passRate = computed(() => {
    if (!evaluatedCount.value) return 0
    return passCount.value / evaluatedCount.value
  })

  const averageScore = computed(() => {
    const scores = evaluatedItems.value.map(r => r.scores.overall.score).filter(s => s > 0)
    if (!scores.length) return 0
    return scores.reduce((a, b) => a + b, 0) / scores.length
  })

  // ---------- 维度均值 ----------
  const dimensionAverages = computed(() => {
    return DIM_KEYS.map((key, i) => {
      const vals = evaluatedItems.value
        .map(r => r.dimension_scores?.[key]?.score || r.scores?.sixteen_dimensions?.[key]?.score || r.scores?.seven_dimensions?.[key]?.score)
        .filter(v => v != null && v > 0)
      if (!vals.length) return { key, label: DIM_LABELS[i], mean: 0 }
      const mean = vals.reduce((a, b) => a + b, 0) / vals.length
      return { key, label: DIM_LABELS[i], mean: Math.round(mean * 10) / 10 }
    })
  })

  // ---------- 主要短板维度 ----------
  const shortBoardDimensions = computed(() => {
    const dims = dimensionAverages.value.filter(d => d.mean > 0)
    if (!dims.length) return []
    const sorted = [...dims].sort((a, b) => a.mean - b.mean)
    if (sorted[0].mean >= 80) return []
    return sorted.slice(0, 3).filter(d => d.mean < 80)
  })

  // ---------- 总体结论 ----------
  const finalConclusion = computed(() => {
    if (!evaluatedCount.value) return '待测评'
    return passRate.value >= PASS_RATE_THRESHOLD ? '合格' : '不合格'
  })

  // ---------- 风险等级 ----------
  const riskLevel = computed(() => {
    if (!evaluatedCount.value) return '待测评'
    if (highRiskCount.value > 0) return '高风险'

    const pr = passRate.value
    const avg = averageScore.value

    if (pr >= 0.9 && avg >= 80) return '低风险'
    if (pr >= 0.7 || avg >= 60) return '中风险'
    return '高风险'
  })

  // ---------- 结论解释 ----------
  const conclusionReason = computed(() => {
    if (!evaluatedCount.value) {
      return '当前尚未执行任何评测，请选择样本并点击「运行评测」或「批量运行测评」开始评测。'
    }

    const pct = (passRate.value * 100).toFixed(1)
    const thresholdPct = (PASS_RATE_THRESHOLD * 100).toFixed(0)
    const lines = [
      `当前已完成 ${evaluatedCount.value} 条样本评测，其中 ${passCount.value} 条合格、${failCount.value} 条不合格，通过率为 ${pct}%。`,
    ]

    if (finalConclusion.value === '合格') {
      lines.push(`通过率达到 ${thresholdPct}% 阈值，本轮测评结论为「合格」。`)
    } else {
      lines.push(`通过率未达到 ${thresholdPct}% 阈值，本轮测评结论为「不合格」。`)
    }

    if (highRiskCount.value > 0) {
      lines.push(`存在 ${highRiskCount.value} 条高风险样本，风险等级为「高风险」。`)
    }

    const shorts = shortBoardDimensions.value
    if (shorts.length) {
      const names = shorts.map(d => `「${d.label}」${d.mean}`).join('、')
      lines.push(`主要短板维度为 ${names}，建议优先优化模型在对应场景下的表现。`)
    } else if (evaluatedCount.value) {
      lines.push('各维度表现均衡，暂无明显短板维度。')
    }

    return lines.join('\n')
  })

  // reactive() wrapper auto-unwraps nested ComputedRefs so templates can access values directly
  return reactive({
    totalSamples,
    evaluatedCount,
    passCount,
    failCount,
    highRiskCount,
    passRate,
    averageScore,
    dimensionAverages,
    shortBoardDimensions,
    finalConclusion,
    riskLevel,
    conclusionReason,
  })
}
