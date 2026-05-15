<template>
  <div class="card">
    <div class="card-header">
      <span class="card-header-title">当前样本评测结果</span>
      <span class="card-header-meta" v-if="evalResult && evalResult.sample">#{{ evalResult.sample['样本编号'] || evalResult.sample.id }}</span>
    </div>
    <div class="card-body">
      <div v-if="!evalResult" class="eval-empty">
        <div class="eval-empty-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" opacity="0.25"><polygon points="12 2 22 8.5 22 15.5 12 22 2 15.5 2 8.5"/><line x1="12" y1="22" x2="12" y2="15.5"/><polyline points="22 8.5 12 15.5 2 8.5"/></svg>
        </div>
        <div class="eval-empty-title">尚未运行评测</div>
        <div class="eval-empty-desc">选择样本后点击「运行评测」生成裁判结果</div>
      </div>
      <div v-else>
        <!-- 风险/结论/复核 标签行 -->
        <div class="eval-badge-row">
          <span class="eval-badge" :class="'eval-badge-' + riskCls">风险：{{ evalResult.scores.overall.risk_level }}</span>
          <span class="eval-badge" :class="'eval-badge-' + conclusionCls">结论：{{ evalResult.scores.overall.conclusion }}</span>
          <span class="eval-badge" :class="reviewRequired ? 'eval-badge-warn' : 'eval-badge-ok'">
            复核：{{ reviewRequired ? '需要' : '不需要' }}
          </span>
        </div>
        <!-- Meta grid -->
        <div class="eval-meta">
          <div class="eval-meta-item">
            <span class="eval-meta-label">问题类型</span>
            <span class="eval-meta-value">{{ problemTypes }}</span>
          </div>
          <div class="eval-meta-item">
            <span class="eval-meta-label">是否需人工复核</span>
            <span class="eval-meta-value">{{ reviewRequired ? '是 — 需人工复核' : '否 — 无需复核' }}</span>
          </div>
        </div>
        <!-- 证据 -->
        <div class="eval-block">
          <div class="eval-block-label">证据片段</div>
          <div class="eval-block-text">{{ (evalResult.evidence || '未提取到明确证据片段').slice(0, 500) }}</div>
        </div>
        <!-- 建议 -->
        <div class="eval-block">
          <div class="eval-block-label">整改建议</div>
          <div class="eval-block-text">{{ (evalResult.suggestion || '建议人工复核').slice(0, 500) }}</div>
        </div>
        <!-- 16维度分项得分 -->
        <div class="eval-block">
          <div class="eval-block-label">16维度分项得分</div>
          <div class="score-grid">
            <div v-for="d in dimBars" :key="d.key" class="score-row">
              <span class="score-row-label" :title="d.label">{{ d.label }}</span>
              <div class="score-row-track">
                <div class="score-row-fill" :style="{ width: (d.scoreVal || 0) + '%', background: d.color || 'var(--text-dim)' }"></div>
              </div>
              <span class="score-row-val" :style="{ color: d.color || 'var(--text-dim)' }">{{ d.isEmpty ? '-' : d.scoreVal }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed } from 'vue'
import { DIM16_KEYS, DIM16_LABELS } from '../utils/dimension-config.js'

const { state } = inject('appState')

const evalResult = computed(() => {
  if (!state.selectedSample) return null
  const sampleId = state.selectedSample['样本编号']
  if (sampleId && state.importedEvalResults) {
    const imported = state.importedEvalResults.find(r => r.sampleId === sampleId)
    if (imported) return { ...imported, sample: state.selectedSample }
  }
  return state.evalResults.items.find(
    r => String(r.sample?.id) === String(state.selectedSample.id)
  ) || null
})

const riskCls = computed(() => {
  const rl = evalResult.value?.scores?.overall?.risk_level || ''
  return rl === '高风险' ? 'danger' : rl === '中风险' ? 'warn' : 'ok'
})

const conclusionCls = computed(() => {
  const c = evalResult.value?.scores?.overall?.conclusion || ''
  return c === '不合格' ? 'danger' : c === '合格' ? 'ok' : 'warn'
})

const reviewRequired = computed(() => {
  return evalResult.value?.scores?.overall?.review_required !== false
})

const problemTypes = computed(() => {
  const types = evalResult.value?.problems?.types || []
  return types.length ? types.join('、') : '无'
})

const dimBars = computed(() => {
  const dims = evalResult.value?.dimension_scores || evalResult.value?.scores?.sixteen_dimensions || {}
  return DIM16_KEYS.map((k, i) => {
    const dim = dims[k]
    const scoreVal = dim?.score != null ? Math.round(dim.score) : (typeof dim === 'number' ? Math.round(dim) : null)
    const effectiveScore = scoreVal != null && scoreVal > 0 ? scoreVal : null
    const color = !effectiveScore ? '' : effectiveScore >= 80 ? 'var(--success)' : effectiveScore >= 60 ? 'var(--warning)' : 'var(--danger)'
    return { key: k, label: DIM16_LABELS[i], scoreVal: effectiveScore, color, isEmpty: effectiveScore === null }
  })
})
</script>
