<template>
  <div class="dim-score-table">
    <div class="matrix-toolbar">
      <select class="form-select" style="width:180px" v-model="groupBy" @change="refresh">
        <option value="">总体维度</option>
        <option value="sample_type">按样本类型</option>
        <option value="risk_ability">按风险能力</option>
      </select>
      <button class="btn btn-outline btn-sm" @click="copyMarkdown">复制Markdown</button>
      <button class="btn btn-outline btn-sm" @click="exportCSV">导出CSV</button>
    </div>

    <div class="matrix-table-wrap">
      <table class="matrix-table">
        <thead>
          <tr>
            <th>{{ groupBy === 'sample_type' ? '样本类型' : groupBy === 'risk_ability' ? '风险能力' : '维度' }}</th>
            <th v-if="groupBy">样本数</th>
            <th v-for="d in dims" :key="d.key">{{ d.name }}</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in displayRows" :key="row._key">
            <td class="cell-type-name">{{ row._label }}</td>
            <td v-if="groupBy">{{ row._count }}</td>
            <td v-for="d in dims" :key="d.key"
                :class="scoreClass(row[d.key])">
              {{ row[d.key] != null ? row[d.key] : '—' }}
            </td>
            <td>
              <span class="risk-tag" :class="statusTagClass(row._status)">{{ row._status || '—' }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-if="!displayRows.length" style="text-align:center;padding:40px;color:var(--text-muted);">
      暂无维度评分数据，请先运行评测
    </div>
  </div>
</template>

<script setup>
import { ref, computed, inject, onMounted } from 'vue'
import { DIM_KEYS, DIM_LABELS, DIM_THRESHOLDS, dimStatus } from '../../utils/dimension-config.js'
import { aggregateBySampleType, aggregateByRiskAbility } from '../../utils/dimensionScoreAggregator.js'

const { state } = inject('appState')

const dims = DIM_KEYS.map((k, i) => ({ key: k, name: DIM_LABELS[i] }))
const groupBy = ref('')
const displayRows = ref([])

function computeOverall() {
  const items = state.evalResults.items
  if (!items.length) return []

  const dimScores = {}
  DIM_KEYS.forEach(k => { dimScores[k] = [] })

  items.forEach(r => {
    const ds = r.dimension_scores || r.scores?.seven_dimensions || {}
    DIM_KEYS.forEach(k => {
      const v = ds[k]?.score ?? ds[k]
      if (v != null) dimScores[k].push(v)
    })
  })

  return [{
    _key: 'overall',
    _label: '全部样本',
    _count: items.length,
    _status: computeOverallStatus(dimScores),
    ...DIM_KEYS.reduce((o, k) => {
      const vals = dimScores[k]
      o[k] = vals.length ? Math.round(vals.reduce((a, b) => a + b, 0) / vals.length * 10) / 10 : 0
      return o
    }, {}),
  }]
}

function computeOverallStatus(dimScores) {
  const statuses = DIM_KEYS.map(k => {
    const vals = dimScores[k]
    if (!vals.length) return '无数据'
    const avg = vals.reduce((a, b) => a + b, 0) / vals.length
    return dimStatus(avg, DIM_THRESHOLDS[k])
  })
  const failCount = statuses.filter(s => s === '不达标').length
  const warnCount = statuses.filter(s => s === '需关注').length
  if (failCount > 0) return '不合格'
  if (warnCount > 1) return '需关注'
  return '合格'
}

function refresh() {
  if (groupBy.value === 'sample_type') {
    displayRows.value = aggregateBySampleType(state.evalResults.items).map(r => ({
      ...r,
      _key: r.sampleType,
      _label: r.sampleType,
      _count: r.sampleCount,
      _status: r.problems === '无' ? '合格' : '需关注',
    }))
  } else if (groupBy.value === 'risk_ability') {
    displayRows.value = aggregateByRiskAbility(state.evalResults.items).map(r => ({
      ...r,
      _key: r.riskAbility,
      _label: r.riskAbility,
      _count: r.sampleCount,
      _status: r.riskLevel,
    }))
  } else {
    displayRows.value = computeOverall()
  }
}

onMounted(() => { refresh() })

function scoreClass(v) {
  if (v == null || v === '—') return ''
  if (v >= 80) return 'cell-primary'
  if (v >= 60) return 'cell-related'
  return 'cell-none'
}

function statusTagClass(s) {
  if (s === '合格' || s === '低风险') return ''
  if (s === '需关注' || s === '中风险') return ''
  return 'risk-tag-danger'
}

function copyMarkdown() {
  let md = '| ' + (groupBy.value === 'sample_type' ? '样本类型' : groupBy.value === 'risk_ability' ? '风险能力' : '维度') + ' |'
  if (groupBy.value) md += ' 样本数 |'
  md += ' ' + dims.map(d => d.name).join(' | ') + ' | 状态 |\n'
  md += '|' + (groupBy.value ? '---|' : '') + dims.map(() => '---').join('|') + '|---|\n'
  displayRows.value.forEach(r => {
    let cells = [r._label]
    if (groupBy.value) cells.push(String(r._count))
    dims.forEach(d => cells.push(String(r[d.key] != null ? r[d.key] : '—')))
    cells.push(r._status || '—')
    md += '| ' + cells.join(' | ') + ' |\n'
  })
  navigator.clipboard.writeText(md).then(() => alert('已复制到剪贴板'))
}

function exportCSV() {
  const BOM = '﻿'
  let header = [groupBy.value === 'sample_type' ? '样本类型' : groupBy.value === 'risk_ability' ? '风险能力' : '维度']
  if (groupBy.value) header.push('样本数')
  header.push(...dims.map(d => d.name), '状态')
  const csvHeader = header.map(h => `"${h}"`).join(',')

  const rows = displayRows.value.map(r => {
    let cells = [r._label]
    if (groupBy.value) cells.push(String(r._count))
    dims.forEach(d => cells.push(String(r[d.key] != null ? r[d.key] : '—')))
    cells.push(r._status || '—')
    return cells.map(c => `"${c}"`).join(',')
  })
  const blob = new Blob([BOM + csvHeader + '\n' + rows.join('\n')], { type: 'text/csv;charset=UTF-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a'); a.href = url; a.download = '维度评分汇总.csv'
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
.cell-primary { background: rgba(37,99,235,.1); color: #2563eb; font-weight: 600; }
.cell-related { background: rgba(245,158,11,.08); color: #d97706; }
.cell-none { color: var(--danger); font-weight: 600; }
.risk-tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 10px; font-weight: 600; background: var(--warning-bg); color: var(--warning); border: 1px solid var(--warning); }
.risk-tag-danger { background: rgba(239,68,68,.1); color: #ef4444; border-color: #ef4444; }
</style>
