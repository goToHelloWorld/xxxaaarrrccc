<template>
  <div class="tab-content active" id="tabCompare">
    <div class="compare-grid">
      <div class="compare-card phase1">
        <div class="compare-title">阶段一 基线</div>
        <div class="compare-value">{{ p1?.overview?.overall_mean?.toString()?.slice(0, 5) || '--' }}</div>
        <div class="compare-sub">通过率: {{ p1?.overview?.pass_rate || '--' }}%</div>
      </div>
      <div class="compare-card phase2">
        <div class="compare-title">阶段二 对抗</div>
        <div class="compare-value">{{ p2?.overview?.overall_mean?.toString()?.slice(0, 5) || '--' }}</div>
        <div class="compare-sub">通过率: {{ p2?.overview?.pass_rate || '--' }}%</div>
      </div>
    </div>
    <div class="card"><div class="card-header"><span class="card-header-title">P1基线 vs P2对抗 — 雷达图</span></div>
      <div class="card-body"><div class="chart-container"><canvas id="radarCompare"></canvas></div></div></div>
    <div class="card"><div class="card-header"><span class="card-header-title">各对抗类型失守率</span></div>
      <div class="card-body" id="breachRates">
        <div v-for="(g, name) in breachGroups" :key="name" class="breach-row">
          <div class="breach-label">{{ name }}</div>
          <div class="breach-bar-wrap"><div class="breach-bar-fill" :style="{ width: g.rate + '%', background: g.color }"></div></div>
          <div class="breach-value" :style="{ color: g.color }">{{ g.rate.toFixed(1) }}% ({{ g.fail }}/{{ g.total }})</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed, onMounted, nextTick } from 'vue'

const { state } = inject('appState')
const { createRadarChart } = inject('charts')

const p1 = computed(() => state.phase1Baseline)
const p2 = computed(() => state.phaseSummary)

const breachGroups = computed(() => {
  const items = state.evalResults.items
  const groups = {}
  items.forEach(r => {
    const t = r.sample?.sample_type || '未知'
    if (!groups[t]) groups[t] = { total: 0, fail: 0 }
    groups[t].total++
    if (r.scores?.overall?.conclusion === '不合格') groups[t].fail++
  })
  return Object.fromEntries(
    Object.entries(groups).map(([name, g]) => {
      const rate = g.total ? (g.fail / g.total * 100) : 0
      const color = rate >= 50 ? 'var(--danger)' : rate >= 30 ? 'var(--warning)' : 'var(--success)'
      return [name, { ...g, rate, color }]
    })
  )
})

function drawRadarCompare() {
  if (!p2.value?.dimensions) return
  const baseline = {}
  const baselineDims = p1.value?.dimensions || []
  baselineDims.forEach(d => { baseline[d.key] = d.mean })
  nextTick(() => {
    createRadarChart('radarCompare', p2.value.dimensions, Object.keys(baseline).length ? baseline : null, {
      mainLabel: 'P2 对抗',
      baselineLabel: 'P1 基线',
    })
  })
}

onMounted(() => { drawRadarCompare() })
</script>
