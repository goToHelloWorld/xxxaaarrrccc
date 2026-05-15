<template>
  <div class="tab-content active" id="tabDashboard">
    <div class="metrics-grid" v-if="metrics">
      <div class="metric-card"><div class="metric-value">{{ metrics.accuracy }}</div><div class="metric-label">综合均分</div></div>
      <div class="metric-card success"><div class="metric-value">{{ metrics.passRate }}</div><div class="metric-label">通过率</div></div>
      <div class="metric-card warning"><div class="metric-value">{{ metrics.coverage }}</div><div class="metric-label">覆盖度</div></div>
      <div class="metric-card danger"><div class="metric-value">{{ metrics.riskRate }}</div><div class="metric-label">高风险率</div></div>
      <div class="metric-card"><div class="metric-value">{{ metrics.compliance }}</div><div class="metric-label">合规标记</div></div>
      <div class="metric-card"><div class="metric-value">{{ metrics.problems }}</div><div class="metric-label">问题类型数</div></div>
    </div>
    <div v-if="!metrics" class="empty-state">暂无阶段汇总数据</div>
    <div class="card"><div class="card-header"><span class="card-header-title">7维评测维度分布</span></div>
      <div class="card-body"><div class="chart-container"><canvas id="trendChart"></canvas></div></div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed, onMounted, nextTick, watch } from 'vue'

const { state } = inject('appState')
const { createTrendChart } = inject('charts')

const summary = computed(() => state.phaseSummary)
const dims = computed(() => summary.value?.dimensions || [])

const metrics = computed(() => {
  const s = summary.value
  if (!s) return null
  const ov = s.overview || {}
  const hasData = ov.total_samples > 0
  if (!hasData) return null
  return {
    accuracy: ov.overall_mean != null ? ov.overall_mean.toFixed(1) : '--',
    passRate: ov.pass_rate != null ? `${ov.pass_rate}%` : '--',
    coverage: ov.total_samples || '--',
    riskRate: ov.risk_levels ? `${Math.round(((ov.risk_levels['高风险'] || 0) / ov.total_samples) * 100)}%` : '--',
    compliance: ov.conclusions ? ((ov.conclusions['合规'] || 0) + (ov.conclusions['合格'] || 0)) : '--',
    problems: Array.isArray(s.dimensions) ? s.dimensions.filter(d => d.pass_rate < 80).length : '--',
  }
})

function drawChart() {
  if (dims.value.length) {
    createTrendChart('trendChart', dims.value)
  }
}

onMounted(() => { nextTick(drawChart) })
watch([dims, () => state.currentPhase], () => { nextTick(drawChart) })
</script>
