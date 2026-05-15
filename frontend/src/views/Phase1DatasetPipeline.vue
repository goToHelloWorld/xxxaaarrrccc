<template>
  <div class="pipeline-page">
    <PipelineHero />

    <PipelineStepNav
      :currentStep="currentStep"
      :steps="steps"
      @goStep="goStep"
    />

    <!-- Step 1: 导入原始数据 -->
    <StepImportData
      v-if="currentStep === 0"
      @imported="onImported"
    />

    <!-- Step 2: 数据解析与清洗 -->
    <StepDataParsing
      v-if="currentStep === 1"
      :datasetId="datasetId"
      @parsed="onParsed"
    />

    <!-- Step 3: 简历层级分类 -->
    <StepClassification
      v-if="currentStep === 2"
      :datasetId="datasetId"
      @classified="onClassified"
    />

    <!-- Step 4: 每类抽取 10 条 -->
    <StepSelectPool
      v-if="currentStep === 3"
      :datasetId="datasetId"
      @selected="onSelected"
      @viewDetail="showDrawer"
    />

    <!-- Step 5: 生成 480 条测评样本 -->
    <StepGenerateSamples
      v-if="currentStep === 4"
      :datasetId="datasetId"
      @generated="onGenerated"
      @viewDetail="showSampleDrawer"
    />

    <!-- Step 6: 复核与导出 -->
    <StepReviewExport
      v-if="currentStep === 5"
      :datasetId="datasetId"
    />

    <!-- 底栏 -->
    <div class="bottom-bar">
      <button v-if="currentStep > 0" class="btn-outline" @click="prevStep">上一步</button>
      <div class="spacer"></div>
      <button
        v-if="currentStep < 5"
        class="btn-primary"
        :disabled="canNextStep === false"
        @click="nextStep"
      >
        {{ steps[currentStep + 1]?.label }}
      </button>
    </div>

    <!-- 详情抽屉 -->
    <SampleDetailDrawer
      :visible="drawerVisible"
      :data="drawerData"
      :type="drawerType"
      @close="drawerVisible = false"
    />
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import PipelineHero from '../components/phase1-pipeline/PipelineHero.vue'
import PipelineStepNav from '../components/phase1-pipeline/PipelineStepNav.vue'
import StepImportData from '../components/phase1-pipeline/StepImportData.vue'
import StepDataParsing from '../components/phase1-pipeline/StepDataParsing.vue'
import StepClassification from '../components/phase1-pipeline/StepClassification.vue'
import StepSelectPool from '../components/phase1-pipeline/StepSelectPool.vue'
import StepGenerateSamples from '../components/phase1-pipeline/StepGenerateSamples.vue'
import StepReviewExport from '../components/phase1-pipeline/StepReviewExport.vue'
import SampleDetailDrawer from '../components/phase1-pipeline/SampleDetailDrawer.vue'

const STORAGE_KEY = 'pj_phase1_pipeline'

const steps = [
  { label: '导入原始数据', completed: false },
  { label: '数据解析与清洗', completed: false },
  { label: '简历层级分类', completed: false },
  { label: '每类抽取 10 条', completed: false },
  { label: '生成 480 条测评样本', completed: false },
  { label: '复核与导出', completed: false },
]

const currentStep = ref(0)
const datasetId = ref(null)

// 步骤完成标记
const stepCompleted = reactive(Array(6).fill(false))

// 抽屉状态
const drawerVisible = ref(false)
const drawerData = ref(null)
const drawerType = ref('sample')

const canNextStep = ref(false)

// ── 事件处理 ────────────────────────────

function onImported(data) {
  datasetId.value = data.dataset_id
  stepCompleted[0] = true
  steps[0].completed = true
  canNextStep.value = true
  saveState()
}

function onParsed() {
  stepCompleted[1] = true
  steps[1].completed = true
  canNextStep.value = true
  saveState()
}

function onClassified() {
  stepCompleted[2] = true
  steps[2].completed = true
  canNextStep.value = true
  saveState()
}

function onSelected() {
  stepCompleted[3] = true
  steps[3].completed = true
  canNextStep.value = true
  saveState()
}

function onGenerated() {
  stepCompleted[4] = true
  steps[4].completed = true
  canNextStep.value = true
  saveState()
}

function nextStep() {
  if (currentStep.value < 5) {
    currentStep.value++
    canNextStep.value = stepCompleted[currentStep.value]
    saveState()
  }
}

function prevStep() {
  if (currentStep.value > 0) {
    currentStep.value--
    canNextStep.value = true
    saveState()
  }
}

function goStep(idx) {
  if (stepCompleted[idx]) {
    currentStep.value = idx
    canNextStep.value = true
    saveState()
  }
}

function showDrawer(data) {
  drawerData.value = data
  drawerType.value = 'resume'
  drawerVisible.value = true
}

function showSampleDrawer(data) {
  drawerData.value = data
  drawerType.value = 'sample'
  drawerVisible.value = true
}

// ── 持久化 ──────────────────────────────

function saveState() {
  const state = {
    currentStep: currentStep.value,
    datasetId: datasetId.value,
    stepCompleted: [...stepCompleted],
    steps: steps.map(s => ({ ...s })),
  }
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  } catch {}
}

function restoreState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const state = JSON.parse(raw)
      currentStep.value = state.currentStep || 0
      datasetId.value = state.datasetId || null
      if (state.stepCompleted) {
        for (let i = 0; i < state.stepCompleted.length; i++) {
          stepCompleted[i] = state.stepCompleted[i]
          steps[i].completed = state.stepCompleted[i]
        }
      }
      canNextStep.value = stepCompleted[currentStep.value]
    }
  } catch {}
}

onMounted(() => {
  restoreState()
})
</script>

<style scoped>
.pipeline-page {
  max-width: 1280px;
  margin: 0 auto;
  padding: 24px;
  min-height: 100vh;
  background: var(--surface);
}

.bottom-bar {
  display: flex;
  align-items: center;
  padding: 16px 0;
  margin-top: 20px;
}

.spacer { flex: 1; }

.btn-primary {
  background: var(--primary);
  color: var(--on-primary);
  border: none;
  padding: 10px 28px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
}
.btn-primary:hover:not(:disabled) { background: var(--primary-active); }
.btn-primary:disabled { opacity: .4; cursor: default; }

.btn-outline {
  background: var(--canvas);
  color: var(--body);
  border: 1px solid var(--hairline);
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}
.btn-outline:hover { background: var(--surface); border-color: var(--primary); color: var(--primary); }
</style>
