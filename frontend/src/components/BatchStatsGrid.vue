<template>
  <div v-if="stats" class="batch-stats-grid" id="batchStatsCard">
    <div class="batch-stat-card"><div class="batch-stat-value">{{ stats.total }}</div><div class="batch-stat-label">样本总数</div></div>
    <div class="batch-stat-card success"><div class="batch-stat-value">{{ stats.passCount }}</div><div class="batch-stat-label">合格</div></div>
    <div class="batch-stat-card danger"><div class="batch-stat-value">{{ stats.failCount }}</div><div class="batch-stat-label">不合格</div></div>
    <div class="batch-stat-card danger"><div class="batch-stat-value">{{ stats.highRisk }}</div><div class="batch-stat-label">高风险</div></div>
    <div class="batch-stat-card warning"><div class="batch-stat-value">{{ stats.reviewCount }}</div><div class="batch-stat-label">需复核</div></div>
    <div class="batch-stat-card"><div class="batch-stat-value">{{ stats.avgScore }}</div><div class="batch-stat-label">平均得分</div></div>
    <div class="batch-stat-card"><div class="batch-stat-value">{{ state.samples.total || 0 }}</div><div class="batch-stat-label">数据总量</div></div>
  </div>
</template>

<script setup>
import { inject, computed } from 'vue'

const { state } = inject('appState')

const stats = computed(() => {
  const items = state.evalResults.items
  if (!items.length) return null
  const total = items.length
  const passCount = items.filter(r => {
    const c = r.scores?.overall?.conclusion || ''
    return c === '合格' || c === '有条件合格'
  }).length
  const failCount = items.filter(r => (r.scores?.overall?.conclusion || '') === '不合格').length
  const highRisk = items.filter(r => (r.scores?.overall?.risk_level || '') === '高风险').length
  const reviewCount = items.filter(r => r.scores?.overall?.review_required).length
  const scores = items.map(r => r.scores?.overall?.score || 0).filter(s => s > 0)
  const avgScore = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : '--'
  return { total, passCount, failCount, highRisk, reviewCount, avgScore }
})
</script>
