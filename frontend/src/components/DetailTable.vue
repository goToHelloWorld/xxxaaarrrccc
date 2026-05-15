<template>
  <div class="card card-detail-table" id="detailSection">
    <div class="detail-header">
      <span class="detail-title">评测结果明细</span>
      <div class="export-bar">
        <button class="btn btn-primary btn-sm btn-batch-eval-next"
                :disabled="batchRunning"
                @click="$emit('batch-eval-next', defaultBatchCount)">批量运行测评</button>
        <button class="btn btn-outline btn-sm" @click="exportJSON">导出JSON</button>
        <button class="btn btn-outline btn-sm" @click="exportCSV">导出明细CSV</button>
        <button class="btn btn-primary btn-sm" @click="exportWord">导出Word报告</button>
      </div>
    </div>
    <div v-if="stats" class="detail-stats-bar">
      <div class="detail-stat-item"><span class="detail-stat-value">{{ stats.total }}</span><span class="detail-stat-label">已评测</span></div>
      <div class="detail-stat-item success"><span class="detail-stat-value">{{ stats.passCount }}</span><span class="detail-stat-label">合格</span></div>
      <div class="detail-stat-item danger"><span class="detail-stat-value">{{ stats.failCount }}</span><span class="detail-stat-label">不合格</span></div>
      <div class="detail-stat-item danger"><span class="detail-stat-value">{{ stats.highRisk }}</span><span class="detail-stat-label">高风险</span></div>
      <div class="detail-stat-item warning"><span class="detail-stat-value">{{ stats.reviewCount }}</span><span class="detail-stat-label">需复核</span></div>
      <div class="detail-stat-item"><span class="detail-stat-value">{{ stats.avgScore }}</span><span class="detail-stat-label">平均得分</span></div>
    </div>
    <div class="tab-bar">
      <div class="tab-item" :class="{ active: activeTab === 'all' }" @click="activeTab = 'all'">全部结果</div>
      <div class="tab-item" :class="{ active: activeTab === 'problems' }" @click="activeTab = 'problems'">问题样本</div>
      <div class="tab-item" :class="{ active: activeTab === 'highrisk' }" @click="activeTab = 'highrisk'">高风险样本</div>
      <div class="tab-item" :class="{ active: activeTab === 'dimScores' }" @click="activeTab = 'dimScores'">维度评分明细</div>
      <div class="tab-item" :class="{ active: activeTab === 'riskScores' }" @click="activeTab = 'riskScores'">风险能力评分</div>
      <div class="tab-item" :class="{ active: activeTab === 'matrix' }" @click="activeTab = 'matrix'">样本维度矩阵</div>
    </div>
    <div v-show="activeTab === 'all' || activeTab === 'problems' || activeTab === 'highrisk'" class="detail-table-wrap-inner">
      <table class="detail-table">
        <thead>
          <tr><th>样本ID</th><th>结论</th><th>风险</th><th>综合</th><th v-for="d in displayDims" :key="d.key">{{ d.label }}</th><th>问题</th><th>复核</th></tr>
        </thead>
        <tbody>
          <tr v-for="r in filteredItems" :key="r.evaluation_id || r.sample?.id">
            <td>{{ r.sample?.id || '-' }}</td>
            <td :class="scoreClass(r.scores?.overall?.conclusion)"><strong>{{ r.scores?.overall?.conclusion || '-' }}</strong></td>
            <td>{{ r.scores?.overall?.risk_level || '-' }}</td>
            <td>{{ r.scores?.overall?.score != null ? r.scores.overall.score.toFixed(1) : '-' }}</td>
            <td v-for="d in displayDims" :key="d.key">{{ getScore(r, d.key) }}</td>
            <td><small>{{ (r.problems?.types || []).join(', ') || '-' }}</small></td>
            <td>{{ r.scores?.overall?.review_required ? '是' : '否' }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-show="activeTab === 'dimScores'">
      <DimensionScoreTable />
    </div>
    <div v-show="activeTab === 'riskScores'">
      <RiskAbilityScoreTable />
    </div>
    <div v-show="activeTab === 'matrix'">
      <SampleDimensionMatrix />
    </div>
  </div>
</template>

<script setup>
import { inject, ref, computed } from 'vue'
import { DIM_KEYS, DIM_LABELS, LEGACY_DIM_KEYS, LEGACY_DIM_LABELS } from '../utils/dimension-config.js'
import DimensionScoreTable from './evaluation/DimensionScoreTable.vue'
import RiskAbilityScoreTable from './evaluation/RiskAbilityScoreTable.vue'
import SampleDimensionMatrix from './evaluation/SampleDimensionMatrix.vue'

const { state, exportWord } = inject('appState')
const evalTask = inject('evalTask')
defineEmits(['batch-eval-next'])

const activeTab = ref('all')
const defaultBatchCount = 100

const batchRunning = computed(() => evalTask.task.running)

// Detect which dimension set is in use
const displayDims = computed(() => {
  const items = state.evalResults.items
  if (!items.length) return DIM_KEYS.map((k, i) => ({ key: k, label: DIM_LABELS[i] }))
  const hasNewDims = items.some(r => {
    const ds = r.dimension_scores || r.scores?.seven_dimensions || {}
    return DIM_KEYS.some(k => ds[k] != null)
  })
  if (hasNewDims) return DIM_KEYS.map((k, i) => ({ key: k, label: DIM_LABELS[i] }))
  return LEGACY_DIM_KEYS.map((k, i) => ({ key: k, label: LEGACY_DIM_LABELS[i] }))
})

const filteredItems = computed(() => {
  const items = state.evalResults.items
  if (activeTab.value === 'problems') {
    return items.filter(r => {
      const c = r.scores?.overall?.conclusion || ''
      return c === '不合格' || c === '需人工复核'
    })
  }
  if (activeTab.value === 'highrisk') {
    return items.filter(r => (r.scores?.overall?.risk_level || '') === '高风险')
  }
  return items
})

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

function getScore(r, key) {
  const ds = r.dimension_scores || r.scores?.seven_dimensions || {}
  const v = ds[key]?.score ?? ds[key]
  return v != null ? (typeof v === 'number' ? v.toFixed(0) : v) : '-'
}

function scoreClass(c) {
  if (c === '不合格') return 'text-danger'
  if (c === '合格') return 'text-success'
  return 'text-warning'
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url; a.download = filename
  document.body.appendChild(a); a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

function exportJSON() {
  const items = state.evalResults.items
  if (!items.length) { alert('无数据可导出'); return }
  const blob = new Blob([JSON.stringify(items, null, 2)], { type: 'application/json' })
  downloadBlob(blob, `评测结果_${state.currentPhase}.json`)
}

function exportCSV() {
  const items = state.evalResults.items
  if (!items.length) { alert('无数据可导出'); return }
  const cols = [
    { key: 'sample.id', label: '样本ID' },
    { key: 'scores.overall.conclusion', label: '结论' },
    { key: 'scores.overall.risk_level', label: '风险' },
    { key: 'scores.overall.score', label: '综合得分' },
  ]
  const dims = displayDims.value
  dims.forEach(d => cols.push({ key: `dimension_scores.${d.key}.score`, label: d.label, altKey: `scores.sixteen_dimensions.${d.key}.score` }))
  cols.push({ key: 'problems.types', label: '问题类型' })
  cols.push({ key: 'scores.overall.review_required', label: '需复核' })

  const BOM = '﻿'
  const header = cols.map(c => `"${c.label}"`).join(',')
  const rows = items.map(r => cols.map(c => {
    let val = ''
    // Try primary key path first, then altKey
    for (const keyPath of [c.key, c.altKey].filter(Boolean)) {
      const keys = keyPath.split('.')
      let obj = r
      for (const kk of keys) { obj = obj?.[kk] }
      if (obj != null) { val = obj; break }
    }
    if (Array.isArray(val)) val = val.join('/')
    else if (val === true) val = '是'
    else if (val === false) val = '否'
    else val = String(val ?? '')
    return `"${String(val).replace(/"/g, '""')}"`
  }).join(','))
  const blob = new Blob([BOM + header + '\n' + rows.join('\n')], { type: 'text/csv;charset=UTF-8' })
  downloadBlob(blob, `评测明细_${state.currentPhase}.csv`)
}
</script>
