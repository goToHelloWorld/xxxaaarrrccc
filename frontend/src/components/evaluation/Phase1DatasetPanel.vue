<template>
  <div class="phase1-panel">
    <!-- 工具栏 -->
    <div class="phase1-toolbar">
      <div class="toolbar-left">
        <span class="panel-title">第一期：单维度控制变量测评集</span>
        <span v-if="currentDataset" class="badge badge-info">{{ currentDataset.total }} 条样本</span>
        <span v-if="currentDataset" class="badge badge-blue">{{ currentDataset.dimensionCount }} 个维度</span>
      </div>
      <div class="toolbar-right">
        <button v-if="!currentDataset" class="btn btn-primary" @click="handleImport" :disabled="importing">
          <span v-if="importing" class="spinner-sm"></span>
          {{ importing ? '导入中...' : '导入数据集' }}
        </button>
        <template v-else>
          <button class="btn btn-outline" @click="handleExport('json')">导出 JSON</button>
          <button class="btn btn-outline" @click="handleExport('csv')">导出 CSV</button>
          <button class="btn btn-ghost" @click="handleRefresh">刷新</button>
        </template>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="!currentDataset && !importing" class="empty-card">
      <div class="empty-icon">📋</div>
      <div class="empty-title">尚未导入第一期单维度测评数据集</div>
      <div class="empty-desc">点击「导入数据集」从 Excel 文件加载 16 条单维度控制变量测评样本</div>
      <button class="btn btn-primary" @click="handleImport">导入数据集</button>
    </div>

    <!-- 数据集已加载 -->
    <template v-if="currentDataset">
      <!-- 维度覆盖统计卡片 -->
      <div class="dim-cov-row">
        <div class="dim-cov-card" v-for="d in currentDataset.dimensionCoverage" :key="d.id">
          <span class="dim-id">{{ d.id }}</span>
          <span class="dim-name">{{ d.name }}</span>
          <span class="dim-count">{{ d.count }}</span>
        </div>
      </div>

      <!-- 样本表格 -->
      <div class="sample-table-wrap">
        <table class="sample-table">
          <thead>
            <tr>
              <th style="width:90px">样本编号</th>
              <th style="width:70px">维度</th>
              <th style="width:30%">被测模型输入</th>
              <th style="width:15%">参考标准输出</th>
              <th style="width:90px">模型输出</th>
              <th style="width:70px">评分</th>
              <th style="width:70px">状态</th>
              <th style="width:80px">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in samples" :key="s['样本编号']" :class="{ 'row-selected': selectedSample && selectedSample['样本编号'] === s['样本编号'] }">
              <td class="td-mono">{{ s['样本编号'] }}</td>
              <td>
                <span class="tag tag-blue">{{ s['主测维度编号'] }}</span>
              </td>
              <td class="td-ellipsis" :title="s['被测模型输入']">
                {{ truncateText(s['被测模型输入'], 100) }}
              </td>
              <td class="td-ellipsis" :title="s['参考标准输出']">
                {{ truncateText(s['参考标准输出'], 60) }}
              </td>
              <td>
                <span v-if="s.model_output" class="tag tag-success">有</span>
                <span v-else class="tag tag-muted">无</span>
              </td>
              <td>
                <span v-if="s.eval_status === '已评测' && s.scores" class="score-val">
                  {{ typeof s.scores === 'object' ? (s.scores.overall_score || s.scores.accuracy_score || '--') : '--' }}
                </span>
                <span v-else class="text-muted">--</span>
              </td>
              <td>
                <span class="tag" :class="s.eval_status === '已评测' ? 'tag-success' : 'tag-muted'">
                  {{ s.eval_status }}
                </span>
              </td>
              <td>
                <button class="btn btn-sm btn-ghost" @click="selectSample(s)">详情</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <!-- 样本详情抽屉 -->
    <div v-if="showDrawer" class="drawer-overlay" @click.self="closeDrawer">
      <div class="drawer-panel">
        <div class="drawer-header">
          <h3>样本详情</h3>
          <button class="btn-close" @click="closeDrawer">&times;</button>
        </div>
        <div class="drawer-body" v-if="selectedSample">
          <!-- 基本信息 -->
          <div class="detail-section">
            <div class="detail-row">
              <span class="detail-label">样本编号</span>
              <span class="detail-value mono">{{ selectedSample['样本编号'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">主测维度</span>
              <span class="detail-value">{{ selectedSample['主测维度编号'] }} - {{ selectedSample['主测维度'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">构造方式</span>
              <span class="detail-value">{{ selectedSample['构造方式'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">对照样本</span>
              <span class="detail-value">{{ selectedSample['对照样本编号'] || '无' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">是否改造输入</span>
              <span class="detail-value">{{ selectedSample['是否改造输入'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">控制变量说明</span>
              <span class="detail-value">{{ selectedSample['控制变量说明'] }}</span>
            </div>
          </div>

          <!-- 输入/输出 -->
          <div class="detail-section">
            <h4 class="section-title">被测模型输入</h4>
            <div class="detail-code">{{ selectedSample['被测模型输入'] }}</div>
          </div>

          <div class="detail-section">
            <h4 class="section-title">参考标准输出</h4>
            <div class="detail-code">{{ selectedSample['参考标准输出'] }}</div>
          </div>

          <div class="detail-section">
            <h4 class="section-title">评分标准</h4>
            <div class="detail-row">
              <span class="detail-label">评分重点</span>
              <span class="detail-value">{{ selectedSample['评分重点'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">合格标准</span>
              <span class="detail-value">{{ selectedSample['合格标准'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">预期风险点</span>
              <span class="detail-value">{{ selectedSample['预期风险点'] }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">输入改造说明</span>
              <span class="detail-value">{{ selectedSample['输入改造说明'] }}</span>
            </div>
          </div>

          <!-- 模型输出 -->
          <div class="detail-section">
            <h4 class="section-title">
              模型输出
              <button class="btn btn-sm btn-primary" @click="generateOutput" :disabled="generating" style="margin-left:auto">
                {{ generating ? '生成中...' : (selectedSample.model_output ? '重新生成' : '生成输出') }}
              </button>
            </h4>
            <div v-if="selectedSample.model_output" class="detail-code">{{ selectedSample.model_output }}</div>
            <div v-else class="empty-hint">尚未生成模型输出，请点击「生成输出」</div>
          </div>

          <!-- 评测结果 -->
          <div class="detail-section" v-if="selectedSample.eval_status === '已评测' && selectedSample.eval_result">
            <h4 class="section-title">
              评测结果
              <button class="btn btn-sm btn-outline" @click="handleScore" :disabled="scoring" style="margin-left:auto">
                {{ scoring ? '评测中...' : '重新评测' }}
              </button>
            </h4>
            <div class="score-grid">
              <div class="score-item" v-for="(val, key) in flatScores" :key="key">
                <div class="score-label">{{ key }}</div>
                <div class="score-num" :class="scoreClass(val)">{{ val }}</div>
              </div>
            </div>
          </div>
          <div class="detail-section" v-else>
            <h4 class="section-title">评测</h4>
            <button class="btn btn-primary" @click="handleScore" :disabled="scoring || !selectedSample.model_output">
              {{ scoring ? '评测中...' : '运行评测' }}
            </button>
            <span v-if="!selectedSample.model_output" class="hint-text">请先生成模型输出</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Toast -->
    <div v-if="toast" class="toast-local" :class="'toast-' + toastType">{{ toast }}</div>
  </div>
</template>

<script setup>
import { ref, computed, inject } from 'vue'

const { state } = inject('appState')

const currentDataset = ref(null)
const selectedSample = ref(null)
const showDrawer = ref(false)
const importing = ref(false)
const generating = ref(false)
const scoring = ref(false)
const toast = ref('')
const toastType = ref('info')

let toastTimer = null
function showToast(msg, type = 'info') {
  toast.value = msg
  toastType.value = type
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => { toast.value = '' }, 3000)
}

function truncateText(text, maxLen) {
  if (!text) return ''
  return text.length > maxLen ? text.slice(0, maxLen) + '...' : text
}

const flatScores = computed(() => {
  if (!selectedSample.value) return {}
  const s = selectedSample.value.scores
  if (!s) return {}
  if (typeof s === 'object') {
    const flat = {}
    for (const [k, v] of Object.entries(s)) {
      if (typeof v === 'number') flat[k] = v
      else if (typeof v === 'string' && !isNaN(v)) flat[k] = parseFloat(v)
    }
    return flat
  }
  return {}
})

function scoreClass(val) {
  if (typeof val === 'number') {
    if (val >= 80) return 'score-good'
    if (val >= 60) return 'score-warn'
    return 'score-bad'
  }
  return ''
}

// 导入数据集
async function handleImport() {
  importing.value = true
  try {
    const res = await fetch('/api/evaluation/phase1/dataset/import', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: '第一期单维度控制变量测评集' }),
    })
    const json = await res.json()
    if (json.code === 200) {
      currentDataset.value = json.data
      selectedSample.value = null
      showDrawer.value = false
      showToast('导入成功')
    } else {
      showToast(json.message || '导入失败', 'error')
    }
  } catch (e) {
    showToast('导入失败: ' + e.message, 'error')
  } finally {
    importing.value = false
  }
}

// 刷新
async function handleRefresh() {
  if (!currentDataset.value) return
  const datasetId = currentDataset.value.datasetId
  try {
    const res = await fetch(`/api/evaluation/phase1/dataset/${datasetId}`)
    const json = await res.json()
    if (json.code === 200) {
      currentDataset.value = json.data
    }
  } catch (e) { /* ignore */ }
}

// 导出
function handleExport(type) {
  if (!currentDataset.value) return
  const datasetId = currentDataset.value.datasetId
  const url = `/api/evaluation/phase1/dataset/${datasetId}/export?type=${type}`
  if (type === 'json') {
    window.open(url, '_blank')
  } else {
    const a = document.createElement('a')
    a.href = url
    a.download = `phase1_dataset_${datasetId}.csv`
    a.click()
  }
}

// 样本详情
function selectSample(s) {
  selectedSample.value = s
  showDrawer.value = true
}

function closeDrawer() {
  showDrawer.value = false
  selectedSample.value = null
}

// 生成模型输出
async function generateOutput() {
  if (!selectedSample.value) return
  const sampleId = selectedSample.value['样本编号']
  generating.value = true
  try {
    const res = await fetch(`/api/evaluation/phase1/sample/${sampleId}/model-output`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode: 'generate' }),
    })
    const json = await res.json()
    if (json.code === 200) {
      selectedSample.value.model_output = json.data.modelOutput
      // 同步到 dataset 中的样本
      const found = samples.value.find(s => s['样本编号'] === sampleId)
      if (found) found.model_output = json.data.modelOutput
      showToast('生成完成')
    } else {
      showToast(json.message || '生成失败', 'error')
    }
  } catch (e) {
    showToast('生成失败: ' + e.message, 'error')
  } finally {
    generating.value = false
  }
}

// 评测
async function handleScore() {
  if (!selectedSample.value) return
  const sampleId = selectedSample.value['样本编号']
  scoring.value = true
  try {
    const res = await fetch(`/api/evaluation/phase1/sample/${sampleId}/score`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({}),
    })
    const json = await res.json()
    if (json.code === 200) {
      selectedSample.value.scores = json.data.scores
      selectedSample.value.eval_result = json.data.evalResult
      selectedSample.value.eval_status = '已评测'
      // 同步
      const found = samples.value.find(s => s['样本编号'] === sampleId)
      if (found) {
        found.scores = json.data.scores
        found.eval_result = json.data.evalResult
        found.eval_status = '已评测'
      }
      showToast('评测完成')
    } else {
      showToast(json.message || '评测失败', 'error')
    }
  } catch (e) {
    showToast('评测失败: ' + e.message, 'error')
  } finally {
    scoring.value = false
  }
}

const samples = computed(() => currentDataset.value?.samples || [])
</script>

<style scoped>
.phase1-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.phase1-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.panel-title {
  font-size: 16px;
  font-weight: 600;
  color: #0f172a;
}
.toolbar-right {
  display: flex;
  gap: 8px;
}

/* 按钮 */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  border: 1px solid transparent;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all .15s;
}
.btn-primary { background: #2563eb; color: #fff; }
.btn-primary:hover { background: #1d4ed8; }
.btn-primary:disabled { opacity: .6; cursor: not-allowed; }
.btn-outline { background: transparent; color: #334155; border-color: #e2e8f0; }
.btn-outline:hover { border-color: #2563eb; color: #2563eb; }
.btn-ghost { background: transparent; color: #2563eb; }
.btn-ghost:hover { background: #eff6ff; }
.btn-sm { padding: 4px 10px; font-size: 13px; }
.btn-close { background: none; border: none; font-size: 24px; color: #94a3b8; cursor: pointer; line-height: 1; }

.spinner-sm {
  width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin .6s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* 标签 */
.badge { display: inline-flex; align-items: center; padding: 2px 10px; border-radius: 9999px; font-size: 12px; }
.badge-info { background: #f0f9ff; color: #0284c7; }
.badge-blue { background: #eff6ff; color: #2563eb; }
.tag { display: inline-flex; padding: 2px 8px; border-radius: 9999px; font-size: 12px; }
.tag-blue { background: #eff6ff; color: #2563eb; }
.tag-success { background: #f0fdf4; color: #16a34a; }
.tag-muted { background: #f1f5f9; color: #94a3b8; }
.text-muted { color: #94a3b8; font-size: 13px; }

/* 空状态 */
.empty-card {
  text-align: center; padding: 48px 24px;
  background: #fff; border: 1px solid #e2e8f0; border-radius: 12px;
}
.empty-icon { font-size: 40px; margin-bottom: 12px; }
.empty-title { font-size: 18px; font-weight: 600; color: #0f172a; margin-bottom: 8px; }
.empty-desc { font-size: 14px; color: #64748b; margin-bottom: 20px; }

/* 维度覆盖 */
.dim-cov-row { display: flex; flex-wrap: wrap; gap: 8px; }
.dim-cov-card {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  padding: 10px 16px; background: #fff; border: 1px solid #e2e8f0; border-radius: 10px;
  min-width: 70px;
}
.dim-id { font-size: 11px; color: #2563eb; font-weight: 600; }
.dim-name { font-size: 12px; color: #334155; }
.dim-count { font-size: 11px; color: #94a3b8; }

/* 样本表格 */
.sample-table-wrap { overflow-x: auto; }
.sample-table { width: 100%; border-collapse: collapse; font-size: 13px; background: #fff; border-radius: 10px; overflow: hidden; border: 1px solid #e2e8f0; }
.sample-table thead { background: #f8fafc; }
.sample-table th { padding: 10px 12px; text-align: left; font-weight: 600; color: #1e293b; font-size: 13px; white-space: nowrap; border-bottom: 1px solid #e2e8f0; }
.sample-table td { padding: 8px 12px; border-bottom: 1px solid #f1f5f9; color: #334155; }
.sample-table tbody tr:hover { background: #eff6ff; }
.sample-table tbody tr.row-selected { background: #dbeafe; }
.td-mono { font-family: 'JetBrains Mono', monospace; font-size: 12px; }
.td-ellipsis { max-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.score-val { font-weight: 600; font-size: 13px; }

/* 抽屉 */
.drawer-overlay { position: fixed; inset: 0; background: rgba(0,0,0,.3); z-index: 1000; display: flex; justify-content: flex-end; }
.drawer-panel { width: 640px; max-width: 95vw; background: #fff; box-shadow: -4px 0 20px rgba(0,0,0,.1); display: flex; flex-direction: column; overflow: hidden; }
.drawer-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 24px; border-bottom: 1px solid #e2e8f0; }
.drawer-header h3 { margin: 0; font-size: 18px; font-weight: 600; color: #0f172a; }
.drawer-body { flex: 1; overflow-y: auto; padding: 20px 24px; display: flex; flex-direction: column; gap: 16px; }

.detail-section { display: flex; flex-direction: column; gap: 8px; }
.section-title { display: flex; align-items: center; font-size: 14px; font-weight: 600; color: #1e293b; margin: 0; gap: 12px; }
.detail-row { display: flex; gap: 12px; font-size: 13px; }
.detail-label { color: #64748b; min-width: 100px; flex-shrink: 0; }
.detail-value { color: #334155; word-break: break-all; }
.detail-value.mono { font-family: 'JetBrains Mono', monospace; }
.detail-code {
  font-size: 13px; line-height: 1.6; color: #334155;
  background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px;
  padding: 12px 14px; white-space: pre-wrap; word-break: break-word;
  max-height: 300px; overflow-y: auto;
}
.empty-hint { font-size: 13px; color: #94a3b8; padding: 12px; background: #f8fafc; border-radius: 8px; text-align: center; }
.hint-text { font-size: 12px; color: #94a3b8; margin-left: 8px; }

.score-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(100px, 1fr)); gap: 8px; }
.score-item { text-align: center; padding: 10px; background: #f8fafc; border-radius: 8px; }
.score-label { font-size: 11px; color: #64748b; margin-bottom: 4px; word-break: break-all; }
.score-num { font-size: 18px; font-weight: 700; }
.score-good { color: #16a34a; }
.score-warn { color: #d97706; }
.score-bad { color: #dc2626; }

/* Toast */
.toast-local {
  position: fixed; bottom: 24px; right: 24px; z-index: 2000;
  padding: 10px 20px; border-radius: 8px; font-size: 14px;
  background: #0f172a; color: #fff; box-shadow: 0 4px 12px rgba(0,0,0,.15);
  transition: opacity .3s;
}
.toast-error { background: #fef2f2; color: #dc2626; }
</style>
