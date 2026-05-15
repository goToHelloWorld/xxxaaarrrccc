<template>
  <div class="sample-dim-matrix">
    <div class="matrix-toolbar">
      <input class="form-input" style="width:200px" v-model="searchText" placeholder="搜索样本类型..." />
      <select class="form-select" style="width:160px" v-model="filterDim">
        <option value="">全部维度</option>
        <option v-for="d in dims" :key="d.key" :value="d.key">{{ d.name }}</option>
      </select>
      <select class="form-select" style="width:180px" v-model="filterRisk">
        <option value="">全部风险能力</option>
        <option v-for="r in riskList" :key="r" :value="r">{{ r }}</option>
      </select>
      <button class="btn btn-outline btn-sm" @click="copyMarkdown">复制Markdown</button>
      <button class="btn btn-outline btn-sm" @click="exportCSV">导出CSV</button>
    </div>

    <div class="matrix-legend">
      <span class="legend-item"><span class="legend-icon primary"></span> 主测维度</span>
      <span class="legend-item"><span class="legend-icon related"></span> 关联维度</span>
      <span class="legend-item"><span class="legend-icon none"></span> 不主要测该维度</span>
      <span class="legend-item"><span class="legend-tag risk-tag">风险能力标签</span></span>
    </div>

    <div class="matrix-table-wrap">
      <table class="matrix-table">
        <thead>
          <tr>
            <th>样本类型</th>
            <th>样本说明</th>
            <th v-for="d in dims" :key="d.key">{{ d.name }}</th>
            <th>风险能力</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in filteredRows" :key="row.id">
            <td class="cell-type-name">{{ row.name }}</td>
            <td class="cell-desc">{{ row.description }}</td>
            <td v-for="d in dims" :key="d.key" class="cell-dim"
                :class="'cell-' + (row.dimensions[d.key] || 'none')"
                :title="dimTooltip(row, d.key)">
              <span class="cell-icon" v-if="row.dimensions[d.key] === 'primary'">&#10003;</span>
              <span class="cell-icon" v-else-if="row.dimensions[d.key] === 'related'">&#10003;</span>
              <span class="cell-icon" v-else>—</span>
            </td>
            <td class="cell-risk">
              <span v-if="row.riskAbilities.length" class="risk-tag">{{ row.riskAbilities[0] }}</span>
              <span v-else class="text-muted">—</span>
            </td>
            <td>
              <button class="btn btn-outline btn-xs" @click="showDetail(row)">查看详情</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 详情弹窗 -->
    <div v-if="detailRow" class="modal-overlay" @click.self="detailRow = null">
      <div class="modal-box">
        <div class="modal-header">
          <span class="modal-title">{{ detailRow.name }}</span>
          <button class="btn-close" @click="detailRow = null">&times;</button>
        </div>
        <div class="modal-body">
          <div class="detail-grid">
            <div><strong>样本说明</strong><p>{{ detailRow.description }}</p></div>
            <div><strong>主测维度</strong><p>{{ (detailRow._config?.primaryDimensions || []).map(k=>dimLabel(k)).join('、') }}</p></div>
            <div><strong>关联维度</strong><p>{{ (detailRow._config?.relatedDimensions || []).map(k=>dimLabel(k)).join('、') || '无' }}</p></div>
            <div><strong>风险能力</strong><p>{{ detailRow.riskAbilities.join('、') || '无' }}</p></div>
            <div><strong>判分重点</strong><p>{{ detailRow._config?.scoringFocus || '—' }}</p></div>
            <div><strong>不合格表现</strong><p>{{ detailRow._config?.failureCases || '—' }}</p></div>
            <div><strong>典型样本示例</strong><p>{{ detailRow._config?.example || '—' }}</p></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { DIM_KEYS, DIM_LABELS } from '../../utils/dimension-config.js'
import { SAMPLE_TYPES, RISK_ABILITIES, sampleTypeConfigs, getDimensionMatrixRow } from '../../utils/sampleTypeConfigs.js'

const dims = DIM_KEYS.map((k, i) => ({ key: k, name: DIM_LABELS[i] }))
const riskList = RISK_ABILITIES

const searchText = ref('')
const filterDim = ref('')
const filterRisk = ref('')
const detailRow = ref(null)
const matrixRows = ref([])

onMounted(async () => {
  try {
    const res = await fetch('/api/evaluation/sample-dimension-matrix')
    const json = await res.json()
    if (json.code === 200 && json.data?.sampleTypes?.length) {
      matrixRows.value = json.data.sampleTypes.map(r => ({
        ...r,
        _config: sampleTypeConfigs.find(c => c.name === r.name),
      }))
    }
  } catch (e) {
    // fallback: use local configs
    matrixRows.value = sampleTypeConfigs.map(c => ({
      id: c.id, name: c.name, description: c.description,
      riskAbilities: c.riskAbilities,
      dimensions: DIM_KEYS.reduce((o, k) => {
        o[k] = c.primaryDimensions.includes(k) ? 'primary'
             : c.relatedDimensions.includes(k) ? 'related' : 'none'
        return o
      }, {}),
      _config: c,
    }))
  }
})

const filteredRows = computed(() => {
  let rows = matrixRows.value
  if (searchText.value) {
    const kw = searchText.value.toLowerCase()
    rows = rows.filter(r => r.name.toLowerCase().includes(kw) || r.description.toLowerCase().includes(kw))
  }
  if (filterDim.value) {
    rows = rows.filter(r => r.dimensions[filterDim.value] !== 'none')
  }
  if (filterRisk.value) {
    rows = rows.filter(r => r.riskAbilities.includes(filterRisk.value))
  }
  return rows
})

function dimLabel(key) {
  const i = DIM_KEYS.indexOf(key)
  return i >= 0 ? DIM_LABELS[i] : key
}

function dimTooltip(row, dimKey) {
  const status = row.dimensions[dimKey]
  if (status === 'primary') return `主测维度：${dimLabel(dimKey)}`
  if (status === 'related') return `关联维度：${dimLabel(dimKey)}`
  return `不主要测${dimLabel(dimKey)}`
}

function showDetail(row) { detailRow.value = row }

function copyMarkdown() {
  let md = '| 样本类型 | ' + dims.map(d => d.name).join(' | ') + ' | 风险能力 |\n'
  md += '|---------|' + dims.map(() => '---').join('|') + '|---|\n'
  filteredRows.value.forEach(r => {
    const cells = [r.name]
    dims.forEach(d => {
      if (r.dimensions[d.key] === 'primary') cells.push('✔ 主测')
      else if (r.dimensions[d.key] === 'related') cells.push('✔ 关联')
      else cells.push('—')
    })
    cells.push(r.riskAbilities[0] || '—')
    md += '| ' + cells.join(' | ') + ' |\n'
  })
  navigator.clipboard.writeText(md).then(() => alert('已复制到剪贴板'))
}

function exportCSV() {
  const BOM = '﻿'
  const header = ['样本类型', '样本说明', ...dims.map(d => d.name), '风险能力'].map(h => `"${h}"`).join(',')
  const rows = filteredRows.value.map(r => {
    const cells = [r.name, r.description]
    dims.forEach(d => {
      cells.push(r.dimensions[d.key] === 'primary' ? '主测' : r.dimensions[d.key] === 'related' ? '关联' : '—')
    })
    cells.push(r.riskAbilities.join('/') || '—')
    return cells.map(c => `"${c}"`).join(',')
  })
  const blob = new Blob([BOM + header + '\n' + rows.join('\n')], { type: 'text/csv;charset=UTF-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a'); a.href = url; a.download = '样本维度矩阵.csv'
  document.body.appendChild(a); a.click(); document.body.removeChild(a); URL.revokeObjectURL(url)
}
</script>

<style scoped>
.matrix-toolbar { display: flex; gap: 10px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }
.matrix-legend { display: flex; gap: 16px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; font-size: 12px; color: var(--text-muted); }
.legend-item { display: flex; align-items: center; gap: 4px; }
.legend-icon { width: 18px; height: 18px; border-radius: 3px; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; }
.legend-icon.primary { background: #2563eb; color: #fff; }
.legend-icon.related { background: #bfdbfe; color: #2563eb; border: 1px solid #2563eb; }
.legend-icon.none { background: #f3f4f6; color: #9ca3af; border: 1px solid #e5e7eb; font-size: 10px; }
.matrix-table-wrap { overflow-x: auto; }
.matrix-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.matrix-table th, .matrix-table td { padding: 8px 10px; border: 1px solid var(--border); text-align: center; white-space: nowrap; }
.matrix-table th { background: var(--bg); font-weight: 600; font-size: 11px; color: var(--text-secondary); }
.matrix-table th:first-child, .matrix-table td:first-child { text-align: left; font-weight: 600; }
.matrix-table td.cell-desc { text-align: left; max-width: 200px; white-space: normal; font-size: 11px; color: var(--text-muted); }
.cell-dim { width: 50px; }
.cell-primary { background: rgba(37,99,235,.12); }
.cell-primary .cell-icon { color: #2563eb; font-weight: 700; font-size: 14px; }
.cell-related { background: rgba(59,130,246,.05); }
.cell-related .cell-icon { color: #93c5fd; font-weight: 600; font-size: 13px; }
.cell-none .cell-icon { color: #d1d5db; font-size: 10px; }
.risk-tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 10px; font-weight: 600; background: var(--warning-bg); color: var(--warning); border: 1px solid var(--warning); }
.modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,.4); z-index: 1000; display: flex; align-items: center; justify-content: center; }
.modal-box { background: var(--surface); border-radius: 12px; padding: 24px; max-width: 560px; width: 90%; max-height: 80vh; overflow-y: auto; box-shadow: 0 8px 30px rgba(0,0,0,.15); }
.modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.modal-title { font-size: 16px; font-weight: 700; }
.btn-close { background: none; border: none; font-size: 20px; cursor: pointer; color: var(--text-muted); }
.detail-grid > div { margin-bottom: 12px; }
.detail-grid strong { display: block; font-size: 11px; color: var(--text-muted); margin-bottom: 2px; text-transform: uppercase; }
.detail-grid p { font-size: 13px; color: var(--text); line-height: 1.6; margin: 0; }
.btn-xs { padding: 2px 8px; font-size: 11px; }
</style>
