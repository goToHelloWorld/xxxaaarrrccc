<template>
  <div class="card card-radar" id="radarCard">
    <div class="card-header">
      <span class="card-header-title">能力维度评测图谱</span>
      <span class="count-info">{{ hasScores ? '当前样本 vs 阶段均值' : '暂无数据' }}</span>
    </div>
    <div class="card-body radar-card-body">
      <div v-if="!hasScores" class="eval-empty-state">
        <div class="eval-empty-title">暂无能力图谱数据</div>
        <div class="eval-empty-desc">运行评测后将展示16维能力分布</div>
      </div>
      <div v-else class="chart-container"><canvas id="radarChart"></canvas></div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed, watch, onMounted, nextTick } from 'vue'

const { state } = inject('appState')
const { createRadarChart } = inject('charts')

const evalResult = computed(() => {
  if (!state.selectedSample) return null
  return state.evalResults.items.find(
    r => String(r.sample?.id) === String(state.selectedSample.id)
  ) || null
})

const hasScores = computed(() => {
  if (!evalResult.value) return false
  const dims = evalResult.value.dimension_scores || evalResult.value.scores?.sixteen_dimensions || evalResult.value.scores?.seven_dimensions || {}
  return Object.values(dims).some(v => v && (v.score > 0 || typeof v === 'number' && v > 0))
})

function drawChart() {
  if (!hasScores.value) return
  const dims = evalResult.value.dimension_scores || evalResult.value.scores?.sixteen_dimensions || evalResult.value.scores?.seven_dimensions
  const baseline = {}
  const baselineDims = state.phaseSummary?.dimensions || []
  baselineDims.forEach(d => { if (d.key != null && d.mean != null) baseline[d.key] = d.mean })

  nextTick(() => {
    createRadarChart('radarChart', dims, Object.keys(baseline).length ? baseline : null, {
      mainLabel: '当前评测结果',
      baselineLabel: '阶段均值基线',
    })
  })
}

onMounted(() => { drawChart() })
watch([evalResult, () => state.phaseSummary], () => { drawChart() })
</script>
