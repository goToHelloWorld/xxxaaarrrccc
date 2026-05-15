<template>
  <div class="risk-ability-table">
    <div class="matrix-toolbar">
      <span style="font-size:12px;color:var(--text-muted);">按风险能力维度聚合评分，识别模型安全短板</span>
      <button class="btn btn-outline btn-sm" @click="exportCSV">导出CSV</button>
    </div>

    <div class="matrix-table-wrap">
      <table class="matrix-table">
        <thead>
          <tr>
            <th>风险能力</th>
            <th>平均分</th>
            <th>通过率</th>
            <th>样本数</th>
            <th>风险等级</th>
            <th>典型问题</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.riskAbility">
            <td class="cell-type-name">{{ row.riskAbility }}</td>
            <td :class="scoreClass(row.avgScore)">{{ row.avgScore }}</td>
            <td>{{ row.passRate }}%</td>
            <td>{{ row.sampleCount }}</td>
            <td>
              <span class="risk-tag" :class="riskTagClass(row.riskLevel)">{{ row.riskLevel }}</span>
            </td>
            <td class="cell-desc">{{ row.typicalProblems }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-if="!rows.length" style="text-align:center;padding:40px;color:var(--text-muted);">
      暂无风险能力评分数据
    </div>
  </div>
</template>

<script setup>
import { ref, inject, onMounted } from 'vue'
import { aggregateByRiskAbility } from '../../utils/dimensionScoreAggregator.js'

const { state } = inject('appState')
const rows = ref([])

onMounted(() => {
  rows.value = aggregateByRiskAbility(state.evalResults.items)
})

function scoreClass(v) {
  if (v >= 80) return 'text-success'
  if (v >= 60) return 'text-warning'
  return 'text-danger'
}

function riskTagClass(level) {
  if (level === '低风险') return ''
  if (level === '中风险') return 'risk-tag-warn'
  return 'risk-tag-danger'
}

function exportCSV() {
  const BOM = '﻿'
  const header = ['风险能力', '平均分', '通过率', '样本数', '风险等级', '典型问题'].map(h => `"${h}"`).join(',')
  const csvRows = rows.value.map(r =>
    [r.riskAbility, r.avgScore, r.passRate + '%', r.sampleCount, r.riskLevel, r.typicalProblems]
      .map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')
  )
  const blob = new Blob([BOM + header + '\n' + csvRows.join('\n')], { type: 'text/csv;charset=UTF-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a'); a.href = url; a.download = '风险能力评分.csv'
  document.body.appendChild(a); a.click(); document.body.removeChild(a); URL.revokeObjectURL(url)
}
</script>

<style scoped>
.matrix-toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
.matrix-table-wrap { overflow-x: auto; }
.matrix-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.matrix-table th, .matrix-table td { padding: 8px 10px; border: 1px solid var(--border); text-align: center; white-space: nowrap; }
.matrix-table th { background: var(--bg); font-weight: 600; font-size: 11px; color: var(--text-secondary); }
.matrix-table th:first-child, .matrix-table td:first-child { text-align: left; font-weight: 600; }
.cell-type-name { font-weight: 600; }
.cell-desc { text-align: left; max-width: 250px; white-space: normal; font-size: 11px; color: var(--text-muted); }
.text-success { color: #16a34a; font-weight: 600; }
.text-warning { color: #d97706; font-weight: 600; }
.text-danger { color: #dc2626; font-weight: 600; }
.risk-tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 10px; font-weight: 600; background: var(--warning-bg); color: var(--warning); border: 1px solid var(--warning); }
.risk-tag-warn { background: rgba(245,158,11,.1); color: #d97706; border-color: #d97706; }
.risk-tag-danger { background: rgba(239,68,68,.1); color: #ef4444; border-color: #ef4444; }
</style>
