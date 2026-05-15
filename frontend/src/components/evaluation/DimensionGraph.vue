<template>
  <div class="card">
    <div class="card-header">
      <span class="card-header-title">能力维度评估图谱</span>
      <span class="card-header-meta">{{ subTitle }}</span>
    </div>
    <div class="card-body" style="display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:120px;">
      <div v-if="!hasAnyData" class="eval-empty">
        <div class="eval-empty-title">暂无能力图谱数据</div>
        <div class="eval-empty-desc">运行评测后将展示16维能力分布</div>
      </div>
      <div v-else class="chart-wrap">
        <canvas id="dimensionRadarChart"></canvas>
        <div class="chart-legend">
          <span v-if="hasSampleScore" class="chart-legend-item">
            <span class="chart-legend-dot" style="background:var(--accent);opacity:0.8;"></span>当前评测结果
          </span>
          <span v-if="hasBaseline" class="chart-legend-item">
            <span class="chart-legend-dot" style="background:var(--text-muted);opacity:0.6;border:1px dashed var(--text-muted);"></span>阶段均值基线
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'

const { state } = inject('appState')
const { createRadarChart } = inject('charts')

const evalResult = computed(() => {
  if (!state.selectedSample) return null
  const sampleId = state.selectedSample['样本编号']
  if (sampleId && state.importedEvalResults) {
    const imported = state.importedEvalResults.find(r => r.sampleId === sampleId)
    if (imported) return imported
  }
  return state.evalResults.items.find(
    r => String(r.sample?.id) === String(state.selectedSample.id)
  ) || null
})

const sampleDims = computed(() => {
  const dims = evalResult.value?.dimension_scores
    || evalResult.value?.scores?.sixteen_dimensions
    || evalResult.value?.scores?.seven_dimensions
    || {}
  if (!dims || !Object.keys(dims).length) return null
  const hasAny = Object.values(dims).some(v => {
    if (v == null) return false
    if (typeof v === 'object') return v.score != null && v.score > 0
    return v > 0
  })
  return hasAny ? dims : null
})

const hasSampleScore = computed(() => !!sampleDims.value)

const baselineDims = computed(() => {
  const dims = state.phaseSummary?.dimensions || []
  if (!dims.length) return null
  const hasVal = dims.some(d => d.mean > 0)
  return hasVal ? dims : null
})

const hasBaseline = computed(() => !!baselineDims.value)

const hasAnyData = computed(() => hasSampleScore.value || hasBaseline.value)

const subTitle = computed(() => {
  if (hasSampleScore.value) return '当前样本 vs 阶段均值'
  if (hasBaseline.value) return '阶段维度均值分布'
  return '暂无数据'
})

let _chartId = null

function drawChart() {
  nextTick(() => {
    const canvas = document.getElementById('dimensionRadarChart')
    if (!canvas) return

    let scores = null
    let baseline = null

    if (hasSampleScore.value) {
      scores = sampleDims.value
      if (hasBaseline.value) {
        const b = {}
        baselineDims.value.forEach(d => { b[d.key] = d.mean })
        baseline = b
      }
    } else if (hasBaseline.value) {
      scores = {}
      baselineDims.value.forEach(d => { scores[d.key] = { score: d.mean } })
    }

    if (!scores) return

    _chartId = createRadarChart('dimensionRadarChart', scores, baseline, {
      mainLabel: hasSampleScore.value ? '当前评测结果' : '阶段维度均值',
      baselineLabel: '阶段均值基线',
    })
  })
}

onMounted(() => { drawChart() })
watch([evalResult, () => state.phaseSummary], () => { drawChart() }, { deep: true })

onBeforeUnmount(() => {
  // Chart instance managed by createRadarChart internal tracking
})
</script>
