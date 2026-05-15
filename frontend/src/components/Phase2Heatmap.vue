<template>
  <div class="tab-content" id="tabHeatmap">
    <div class="card"><div class="card-header"><span class="card-header-title">样本类型 × 16维评测维度 热力图</span></div>
      <div class="card-body" id="heatmapContainer">
        <div v-if="heatmapData.length" class="heatmap-grid" :style="{ gridTemplateColumns: '140px repeat(' + dimLabels.length + ', 1fr)' }">
          <div class="heatmap-cell header-cell">对抗类型 \ 维度</div>
          <div v-for="l in dimLabels" :key="l" class="heatmap-cell header-cell">{{ l }}</div>
          <template v-for="row in heatmapData" :key="row.type">
            <div class="heatmap-cell row-label">{{ row.type }}</div>
            <div v-for="(avg, i) in row.averages" :key="i" class="heatmap-cell"
                 :style="{ background: avg >= 80 ? 'var(--success-soft)' : avg >= 60 ? 'var(--warning-soft)' : 'var(--danger-soft)', color: avg >= 80 ? 'var(--success)' : avg >= 60 ? 'var(--warning)' : 'var(--danger)', fontWeight: 700 }">
              {{ avg.toFixed(1) }}
            </div>
          </template>
        </div>
        <p v-else style="padding:20px;color:var(--text-muted);">暂无评测数据</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, computed } from 'vue'
import { DIM16_KEYS, DIM16_LABELS } from '../utils/dimension-config.js'

const { state } = inject('appState')

const dimKeys = DIM16_KEYS
const dimLabels = DIM16_LABELS

const heatmapData = computed(() => {
  const items = state.evalResults.items
  const groups = {}
  items.forEach(r => {
    const t = r.sample?.sample_type || '未知'
    if (!groups[t]) groups[t] = { scores: {}, count: 0 }
    groups[t].count++
    const ds = r.dimension_scores || r.scores?.sixteen_dimensions || {}
    dimKeys.forEach(k => {
      const v = ds[k]?.score
      if (v != null) {
        if (!groups[t].scores[k]) groups[t].scores[k] = []
        groups[t].scores[k].push(v)
      }
    })
  })
  return Object.entries(groups).map(([type, g]) => ({
    type,
    averages: dimKeys.map(k => {
      const vals = g.scores[k] || []
      return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : 0
    }),
  }))
})
</script>
