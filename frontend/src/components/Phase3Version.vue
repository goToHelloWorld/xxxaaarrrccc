<template>
  <div class="tab-content active" id="tabVersion">
    <div class="card"><div class="card-header"><span class="card-header-title">多版本维度对比</span></div>
      <div class="card-body"><div class="chart-container"><canvas id="versionRadar"></canvas></div></div>
    </div>
    <div class="card"><div class="card-header"><span class="card-header-title">版本间维度变化 (Δ)</span></div>
      <div class="card-body">
        <div v-if="diffData.length" class="detail-table-wrap-inner">
          <table class="detail-table">
            <thead><tr><th>维度</th><th>当前分值</th><th>基线分值</th><th>变化量</th></tr></thead>
            <tbody>
              <tr v-for="d in diffData" :key="d.key">
                <td>{{ d.label }}</td>
                <td>{{ d.current }}</td>
                <td>{{ d.baseline }}</td>
                <td :class="d.deltaCls"><strong>{{ d.delta }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-else class="empty-state" style="padding:20px;">暂无基线数据可供对比</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed, onMounted, nextTick, watch } from 'vue'
import { DIM_KEYS, DIM_LABELS } from '../utils/dimension-config.js'

const { state } = inject('appState')
const { createRadarChart } = inject('charts')

const dims = computed(() => state.phaseSummary?.dimensions || [])
const baseline = computed(() => {
  const b = state.phase1Baseline
  if (!b?.dimensions) return null
  const map = {}
  b.dimensions.forEach(d => { map[d.key] = d })
  return map
})

const diffData = computed(() => {
  if (!baseline.value) return []
  const dimMap = {}
  dims.value.forEach(d => { dimMap[d.key] = d })
  return DIM_KEYS.map((key, i) => {
    const current = dimMap[key]
    const base = baseline.value[key]
    const curMean = current?.mean || 0
    const baseMean = base?.mean || 0
    const delta = curMean - baseMean
    return {
      key, label: DIM_LABELS[i],
      current: curMean.toFixed(1),
      baseline: baseMean.toFixed(1),
      delta: (delta >= 0 ? '+' : '') + delta.toFixed(1),
      deltaCls: delta >= 0 ? 'text-success' : 'text-danger',
    }
  })
})

function drawChart() {
  if (dims.value.length) {
    createRadarChart('versionRadar', dims.value, baseline.value, {
      mainLabel: '当前版本',
      baselineLabel: '基线版本',
    })
  }
}

onMounted(() => { nextTick(drawChart) })
watch([dims, () => state.currentPhase], () => { nextTick(drawChart) })
</script>
