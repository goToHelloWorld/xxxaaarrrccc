<template>
  <div id="loadingOverlay" class="loading-overlay" style="display:none;">
    <div class="spinner"></div>
  </div>
  <div id="toast" class="toast"></div>

  <DarkHeader @toggle-theme="toggleTheme" />

  <div class="app-shell" v-if="currentPage !== 'phase1-single-dim' && currentPage !== 'phase1-pipeline'">
    <!-- Hero: 选择测评任务 + 导入 + API配置 -->
    <DatasetImportHero
      :dataset="state.importedDataset"
      :importing="state.importing"
      :active-task="state.selectedTask"
      @selectTask="handleSelectTask"
      @import="handleImport"
      @export="handleExport"
      @openConfig="showConfigDrawer = true" />

    <!-- KPI 统计行 -->
    <div v-if="state.importedDataset" class="stat-row" style="margin-bottom:14px;">
      <div class="stat-item">
        <span class="stat-value">{{ state.importedDataset.total || 0 }}</span>
        <span class="stat-label">样本总数</span>
      </div>
      <div class="stat-item">
        <span class="stat-value stat-accent">{{ state.importedDataset.dimensionCount || 0 }}</span>
        <span class="stat-label">覆盖维度</span>
      </div>
      <div class="stat-item">
        <span class="stat-value" style="color:var(--success);">{{ generatedCount }}</span>
        <span class="stat-label">已生成输出</span>
      </div>
      <div class="stat-item">
        <span class="stat-value" style="color:var(--accent);">{{ evaluatedCount }}</span>
        <span class="stat-label">已评分</span>
      </div>
      <div class="stat-item">
        <span class="stat-value" style="color:var(--warning);">{{ unevaluatedCount }}</span>
        <span class="stat-label">未评测</span>
      </div>
      <div class="stat-spacer" style="flex:1;"></div>
      <button class="btn btn-primary btn-sm" @click="showBatchDrawer = true" :disabled="unevaluatedCount === 0">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="5 3 19 12 5 21 5 3"/></svg>
        批量测评
      </button>
    </div>

    <!-- Bento Grid -->
    <div class="bento-grid">
      <!-- 左列: 样本列表 + 样本详情 -->
      <div class="bento-3" style="display:flex;flex-direction:column;gap:10px;">
        <SampleList @select-sample="handleSelectSample" />
        <SampleDetail
          ref="sampleDetailRef"
          @generate="handleGenerate"
          @evaluate="handleEvaluate" />
      </div>

      <!-- 右列: 评测结果 + 能力图谱 + 任务记录 -->
      <div class="bento-2" style="display:flex;flex-direction:column;gap:10px;">
        <EvalResultCard />
        <DimensionGraph />
        <TaskHistory
          :active-task-id="currentTaskId"
          @retest="handleRetest"
          @complete="handleCompleteTask" />
      </div>
    </div>
  </div>

  <!-- API 配置抽屉 -->
  <ModelConfigDrawer
    :visible="showConfigDrawer"
    @close="showConfigDrawer = false"
    @saved="handleConfigSaved" />

  <!-- 批量测评抽屉 -->
  <BatchEvalDrawer
    :visible="showBatchDrawer"
    :total-samples="state.importedSamples.total || 0"
    :unevaluated="unevaluatedCount"
    @close="showBatchDrawer = false"
    @done="handleBatchDone" />

  <!-- 独立页面 -->
  <Phase1SingleDimPage v-if="currentPage === 'phase1-single-dim'" />
  <Phase1DatasetPipeline v-if="currentPage === 'phase1-pipeline'" />
</template>

<script setup>
import { inject, provide, ref, computed, onMounted, onBeforeUnmount } from 'vue'
import DarkHeader from './components/DarkHeader.vue'
import SampleList from './components/SampleList.vue'
import SampleDetail from './components/SampleDetail.vue'
import EvalResultCard from './components/EvalResultCard.vue'
import DimensionGraph from './components/evaluation/DimensionGraph.vue'
import DatasetImportHero from './components/DatasetImportHero.vue'
import ModelConfigDrawer from './components/ModelConfigDrawer.vue'
import BatchEvalDrawer from './components/BatchEvalDrawer.vue'
import TaskHistory from './components/TaskHistory.vue'
import Phase1SingleDimPage from './components/phase1-single/Phase1SingleDimPage.vue'
import Phase1DatasetPipeline from './views/Phase1DatasetPipeline.vue'

const { state, showToast, checkHealth, loadImportedDataset, importDataset,
       selectImportedSample, generateImportedOutput, evaluateImportedSample,
       exportDataset, loadImportedSamples } = inject('appState')
const { toggleTheme } = inject('theme')

const sampleDetailRef = ref(null)
const showConfigDrawer = ref(false)
const showBatchDrawer = ref(false)
const currentTaskId = ref('')
const currentPage = ref('')

provide('showConfigDrawer', () => { showConfigDrawer.value = true })

const generatedCount = computed(() => {
  const items = state.importedSamples?.items || []
  return items.filter(s => s['被测模型输出'] && s['被测模型输出'].trim()).length
})

const evaluatedCount = computed(() => {
  const items = state.importedSamples?.items || []
  return items.filter(s => s['评分结果'] && s['评分结果'].trim()).length
})

const unevaluatedCount = computed(() => {
  if (!state.importedDataset) return 0
  const items = state.importedSamples?.items || []
  return items.filter(s => !s['评分结果'] || !String(s['评分结果']).trim()).length
})

function onHashChange() {
  const hash = window.location.hash.replace('#', '')
  if (hash === 'phase1-single-dim') {
    currentPage.value = 'phase1-single-dim'
    return
  }
  if (hash === 'phase1-pipeline') {
    currentPage.value = 'phase1-pipeline'
    return
  }
  currentPage.value = ''
}

async function handleImport(file) {
  await importDataset(file)
  await createOrUpdateTask()
}

function handleSelectTask(taskKey) {
  state.selectedTask = taskKey
}

function handleExport(format) {
  exportDataset(format)
}

function handleSelectSample(sample) {
  selectImportedSample(sample)
}

async function handleGenerate() {
  const sample = state.selectedSample
  if (!sample) return
  await generateImportedOutput(sample['样本编号'])
}

async function handleEvaluate() {
  const sample = state.selectedSample
  if (!sample) return
  await evaluateImportedSample(sample['样本编号'])
}

function handleConfigSaved() {
  showToast('模型配置已更新', 'success')
}

async function handleBatchDone(result) {
  showBatchDrawer.value = false
  showToast(`批量测评完成 · 成功 ${result.success} 失败 ${result.fail}`, 'success')
  await loadImportedSamples(state.importedSamples.page)
  if (state.selectedSample) {
    const updated = state.importedSamples.items.find(s => s['样本编号'] === state.selectedSample['样本编号'])
    if (updated) selectImportedSample(updated)
  }
  // 自动创建/更新任务
  await createOrUpdateTask()
}

async function createOrUpdateTask() {
  try {
    const res = await fetch('/api/tasks', { method: 'POST' })
    const data = await res.json()
    if (data.code === 200) {
      currentTaskId.value = data.data.id
    }
  } catch (e) { /* ignore */ }
}

async function handleRetest(task) {
  try {
    const res = await fetch(`/api/tasks/${task.id}/retest`, { method: 'POST' })
    const data = await res.json()
    if (data.code === 200) {
      showToast('已恢复模型配置，请导入新数据集', 'info')
      showConfigDrawer.value = false
    }
  } catch (e) {
    showToast('复测失败', 'error')
  }
}

async function handleCompleteTask(task) {
  try {
    await fetch(`/api/tasks/${task.id}/complete`, { method: 'POST' })
    showToast('任务已标记为完成', 'success')
  } catch (e) {
    showToast('操作失败', 'error')
  }
}

onMounted(async () => {
  const initHash = window.location.hash.replace('#', '')
  if (initHash === 'phase1-single-dim') {
    currentPage.value = 'phase1-single-dim'
    window.addEventListener('hashchange', onHashChange)
    return
  }
  if (initHash === 'phase1-pipeline') {
    currentPage.value = 'phase1-pipeline'
    window.addEventListener('hashchange', onHashChange)
    return
  }

  checkHealth()
  await loadImportedDataset()
  window.addEventListener('hashchange', onHashChange)
})

onBeforeUnmount(() => {
  window.removeEventListener('hashchange', onHashChange)
})
</script>
