<template>
  <div class="p1sd-root">
    <!-- Toast -->
    <div v-if="toast.text" class="p1sd-toast" :class="'toast-' + toast.type">{{ toast.text }}</div>

    <!-- Hero -->
    <DatasetHero
      :dataset="dataset"
      :importing="importing"
      @import="handleImport"
      @export="handleExport"
    />

    <!-- 校验结果 -->
    <div v-if="validation && (validation.errors.length || validation.warnings.length)" class="val-panel">
      <div v-for="e in validation.errors" :key="e" class="val-msg val-err">{{ e }}</div>
      <div v-for="w in validation.warnings" :key="w" class="val-msg val-warn">{{ w }}</div>
    </div>

    <template v-if="samples.length">
      <!-- 统计卡片 -->
      <DatasetStatsCards :stats="stats" />

      <!-- 维度覆盖 -->
      <DimensionCoverageGrid
        :coveredDims="coveredDims"
        :activeDim="filterDim"
        @filter-dim="handleFilterDim"
      />

      <!-- 样本表格 -->
      <SampleTable
        :samples="filteredSamples"
        :keyword="keyword"
        :statusFilter="statusFilter"
        @update:keyword="keyword = $event"
        @update:statusFilter="statusFilter = $event"
        @view-detail="openDrawer"
        @copy="handleCopy"
      />
    </template>

    <!-- 空状态 -->
    <div v-else-if="!importing" class="empty-state">
      <div class="empty-icon">📋</div>
      <div class="empty-title">尚未导入第一期单维度控制变量测评数据集</div>
      <div class="empty-desc">点击「导入 Excel」从 Excel 文件加载 16 条单维度测评样本</div>
    </div>

    <!-- 详情抽屉 -->
    <SampleDrawer
      :visible="drawerVisible"
      :sample="selectedSample"
      :saving="saving"
      :generating="generating"
      :evaluating="evaluating"
      @close="drawerVisible = false"
      @copy="handleCopy"
      @save="handleSave"
      @generate-output="handleGenerateOutput"
      @auto-evaluate="handleAutoEvaluate"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import DatasetHero from './DatasetHero.vue'
import DatasetStatsCards from './DatasetStatsCards.vue'
import DimensionCoverageGrid from './DimensionCoverageGrid.vue'
import SampleTable from './SampleTable.vue'
import SampleDrawer from './SampleDrawer.vue'
import { validatePhase1Dataset, D1_TO_D16 } from '../../utils/phase1Validator.js'
import { exportCSV, exportJSON } from '../../utils/phase1Exporter.js'
import { copyToClipboard } from '../../utils/clipboard.js'
import * as api from '../../api/phase1SingleDataset.js'

const STORAGE_KEY = 'pj_phase1_single_dim_dataset'

// ── 状态 ──
const dataset = ref(null)
const filterDim = ref('')
const keyword = ref('')
const statusFilter = ref('')
const drawerVisible = ref(false)
const selectedSample = ref(null)
const importing = ref(false)
const saving = ref(false)
const generating = ref(false)
const evaluating = ref(false)
const toast = ref({ text: '', type: 'info' })

let toastTimer = null
function showToast(text, type = 'info') {
  toast.value = { text, type }
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => { toast.value = { text: '', type: 'info' } }, 3000)
}

// ── 计算属性 ──
const samples = computed(() => dataset.value?.samples || [])

const filteredSamples = computed(() => {
  let list = samples.value
  if (filterDim.value) {
    list = list.filter(s => s['主测维度编号'] === filterDim.value)
  }
  return list
})

const coveredDims = computed(() =>
  D1_TO_D16.filter(d => samples.value.some(s => s['主测维度编号'] === d))
)

const stats = computed(() => {
  const s = samples.value
  const total = s.length
  const hasOutput = s.filter(x => x['被测模型输出'] && String(x['被测模型输出']).trim()).length
  const scored = s.filter(x => x['评分结果'] && String(x['评分结果']).trim()).length
  const needReview = s.filter(x => ['不合格', '需复核'].includes(x['评分结果'] || '')).length
  return {
    total,
    dimensionCount: coveredDims.value.length,
    pendingOutput: total - hasOutput,
    hasOutput,
    scored,
    needReview,
  }
})

const validation = computed(() => {
  if (!samples.value.length) return null
  return validatePhase1Dataset(samples.value)
})

// ── 持久化 ──
function loadFromStorage() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) { dataset.value = JSON.parse(raw) }
  } catch { /* ignore */ }
}

function saveToStorage() {
  try {
    if (dataset.value) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(dataset.value))
    }
  } catch { /* ignore */ }
}

let _saveTimer = null
function debouncedSave() {
  clearTimeout(_saveTimer)
  _saveTimer = setTimeout(saveToStorage, 300)
}
watch(dataset, () => debouncedSave(), { deep: true })

// ── 操作 ──
async function handleImport() {
  importing.value = true
  try {
    const data = await api.importDataset({ name: '第一期单维度控制变量测评集' })
    dataset.value = { ...data, importedAt: data.importedAt || new Date().toISOString() }
    saveToStorage()
    showToast('导入成功')
  } catch (e) {
    showToast('导入失败: ' + e.message, 'error')
  } finally {
    importing.value = false
  }
}

function handleExport(type) {
  if (type === 'json') {
    exportJSON(samples.value, '第一期单维度控制变量测评集.json')
  } else if (type === 'csv') {
    exportCSV(samples.value, '第一期单维度控制变量测评集.csv')
  } else {
    api.downloadExport(type)
  }
  showToast('导出成功')
}

function handleFilterDim(dimId) {
  filterDim.value = dimId
  keyword.value = ''
}

async function handleCopy(text, label) {
  const ok = await copyToClipboard(text)
  showToast(ok ? `已复制${label || ''}` : '复制失败', ok ? 'info' : 'error')
}

function openDrawer(sample) {
  selectedSample.value = sample
  drawerVisible.value = true
}

async function handleGenerateOutput(sampleId) {
  generating.value = true
  try {
    const data = await api.generateModelOutput(sampleId)
    updateLocalSample(sampleId, { '被测模型输出': data.modelOutput })
    if (selectedSample.value?.['样本编号'] === sampleId) {
      // 创建新对象引用，触发 SampleDrawer 的 watch
      selectedSample.value = { ...selectedSample.value, '被测模型输出': data.modelOutput }
    }
    showToast('生成完成')
  } catch (e) {
    showToast('生成失败: ' + e.message, 'error')
  } finally {
    generating.value = false
  }
}

async function handleAutoEvaluate(sampleId) {
  const sample = samples.value.find(s => s['样本编号'] === sampleId)
  if (!sample?.['被测模型输出']?.trim()) {
    showToast('请先生成或填写「被测模型输出」', 'error')
    return
  }
  evaluating.value = true
  try {
    const data = await api.runEvaluation(sampleId)
    const updates = {
      '评分结果': data['评分结果'] || '',
      '得分': data['得分'] || '',
      '问题说明': data['问题说明'] || '',
    }
    updateLocalSample(sampleId, updates)
    if (selectedSample.value?.['样本编号'] === sampleId) {
      selectedSample.value = { ...selectedSample.value, ...updates }
    }
    showToast('评测完成')
  } catch (e) {
    showToast('评测失败: ' + e.message, 'error')
  } finally {
    evaluating.value = false
  }
}

async function handleSave({ sampleId, modelOutput, scoreResult, scoreValue, scoreNote }) {
  saving.value = true
  try {
    // 保存模型输出
    if (modelOutput !== undefined) {
      await api.updateModelOutput(sampleId, modelOutput)
    }
    // 保存评分
    if (scoreResult !== undefined || scoreValue !== undefined || scoreNote !== undefined) {
      await api.updateScore(sampleId, { scoreResult, scoreValue, scoreNote })
    }
    // 更新本地
    updateLocalSample(sampleId, {
      '被测模型输出': modelOutput,
      '评分结果': scoreResult,
      '得分': String(scoreValue || ''),
      '问题说明': scoreNote,
    })
    if (selectedSample.value?.['样本编号'] === sampleId) {
      selectedSample.value['被测模型输出'] = modelOutput
      selectedSample.value['评分结果'] = scoreResult
      selectedSample.value['得分'] = String(scoreValue || '')
      selectedSample.value['问题说明'] = scoreNote
    }
    showToast('保存成功')
  } catch (e) {
    showToast('保存失败: ' + e.message, 'error')
  } finally {
    saving.value = false
  }
}

function updateLocalSample(sampleId, updates) {
  const idx = samples.value.findIndex(s => s['样本编号'] === sampleId)
  if (idx >= 0) {
    Object.assign(samples.value[idx], updates)
    saveToStorage()
  }
}

onMounted(() => { loadFromStorage() })
</script>

<style scoped>
.p1sd-root {
  display: flex; flex-direction: column; gap: 20px;
  max-width: 1300px; margin: 0 auto; padding: 24px;
}
.empty-state { text-align: center; padding: 64px 24px; }
.empty-icon { font-size: 48px; margin-bottom: 16px; }
.empty-title { font-size: 18px; font-weight: 600; color: #0f172a; margin-bottom: 8px; }
.empty-desc { font-size: 14px; color: #64748b; }
.val-panel { display: flex; flex-direction: column; gap: 4px; padding: 12px 16px; border-radius: 10px; background: #fff; border: 1px solid #e2e8f0; }
.val-msg { font-size: 13px; }
.val-err { color: #dc2626; }
.val-warn { color: #d97706; }
.p1sd-toast { position: fixed; bottom: 24px; right: 24px; z-index: 3000; padding: 10px 20px; border-radius: 8px; font-size: 14px; background: #0f172a; color: #fff; box-shadow: 0 4px 12px rgba(0,0,0,.15); }
.toast-error { background: #fef2f2; color: #dc2626; }
</style>
