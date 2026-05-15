<template>
  <div class="step-panel">
    <h3 class="step-title">Step 1: 导入原始数据</h3>
    <p class="step-desc">支持 CSV / Excel / JSON / JSONL 格式。自动识别 query 和 expected_output 字段。</p>

    <div class="upload-zone" @dragover.prevent @drop.prevent="handleDrop" :class="{ dragging }">
      <input type="file" ref="fileInput" accept=".csv,.xlsx,.xls,.json,.jsonl" @change="handleFileChange" hidden />
      <div class="upload-icon">📁</div>
      <div class="upload-text">拖拽文件到此处，或点击选择文件</div>
      <div class="upload-hint">支持 .csv .xlsx .xls .json .jsonl</div>
      <button class="btn-primary" @click="$refs.fileInput.click()">选择文件</button>
    </div>

    <div v-if="file" class="file-info">
      <span class="file-name">{{ file.name }}</span>
      <span class="file-size">{{ formatSize(file.size) }}</span>
      <span class="file-type">{{ file.type || '未知类型' }}</span>
    </div>

    <div v-if="loading" class="loading-bar"><div class="loading-fill"></div></div>

    <div v-if="result" class="result-card">
      <h4>导入结果</h4>
      <div class="stat-row">
        <div class="stat-item"><span class="stat-val">{{ result.raw_count }}</span><span class="stat-lbl">原始样本总数</span></div>
        <div class="stat-item" v-if="result.field_report">
          <span class="stat-val" :class="result.field_report.mapped_query ? 'ok' : 'warn'">
            {{ result.field_report.mapped_query || '未识别' }}
          </span>
          <span class="stat-lbl">query 字段</span>
        </div>
        <div class="stat-item" v-if="result.field_report">
          <span class="stat-val" :class="result.field_report.mapped_expected ? 'ok' : 'warn'">
            {{ result.field_report.mapped_expected || '未识别' }}
          </span>
          <span class="stat-lbl">expected_output 字段</span>
        </div>
      </div>
      <div v-if="result.field_report?.all_fields" class="field-list">
        <span class="field-tag" v-for="f in result.field_report.all_fields" :key="f">{{ f }}</span>
      </div>
    </div>

    <div v-if="error" class="error-msg">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { importFile } from '../../api/phase1Pipeline.js'

const emit = defineEmits(['imported'])

const fileInput = ref(null)
const file = ref(null)
const loading = ref(false)
const dragging = ref(false)
const result = ref(null)
const error = ref(null)

function handleFileChange(e) {
  const f = e.target.files?.[0]
  if (f) processFile(f)
}

function handleDrop(e) {
  const f = e.dataTransfer?.files?.[0]
  if (f) processFile(f)
  dragging.value = false
}

async function processFile(f) {
  file.value = f
  error.value = null
  loading.value = true
  try {
    const data = await importFile(f)
    result.value = data
    emit('imported', data)
  } catch (e) {
    error.value = e.message || '导入失败'
  } finally {
    loading.value = false
  }
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
</script>

<style scoped>
.step-panel {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 24px;
}
.step-title { font-size: 18px; font-weight: 600; margin: 0 0 4px; color: #0f172a; }
.step-desc { font-size: 13px; color: #64748b; margin: 0 0 20px; }
.upload-zone {
  border: 2px dashed #cbd5e1;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  transition: all .2s;
  cursor: pointer;
}
.upload-zone:hover, .upload-zone.dragging {
  border-color: #2563eb;
  background: #eff6ff;
}
.upload-icon { font-size: 40px; margin-bottom: 8px; }
.upload-text { font-size: 15px; color: #334155; margin-bottom: 4px; }
.upload-hint { font-size: 12px; color: #94a3b8; margin-bottom: 16px; }
.btn-primary {
  background: #2563eb;
  color: #fff;
  border: none;
  padding: 8px 20px;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}
.btn-primary:hover { background: #1d4ed8; }
.file-info {
  margin-top: 16px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
  display: flex;
  gap: 16px;
  align-items: center;
  font-size: 13px;
}
.file-name { font-weight: 600; color: #0f172a; }
.file-size, .file-type { color: #64748b; }
.loading-bar {
  margin-top: 16px;
  height: 3px;
  background: #e2e8f0;
  border-radius: 2px;
  overflow: hidden;
}
.loading-fill {
  height: 100%;
  width: 60%;
  background: #2563eb;
  border-radius: 2px;
  animation: loading 1.5s infinite;
}
@keyframes loading {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(200%); }
}
.result-card {
  margin-top: 20px;
  padding: 20px;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  border-radius: 10px;
}
.result-card h4 { margin: 0 0 12px; font-size: 15px; color: #166534; }
.stat-row { display: flex; gap: 24px; margin-bottom: 12px; }
.stat-item { display: flex; flex-direction: column; }
.stat-val { font-size: 22px; font-weight: 700; color: #0f172a; }
.stat-val.ok { color: #10b981; }
.stat-val.warn { color: #f59e0b; }
.stat-lbl { font-size: 12px; color: #64748b; }
.field-list { display: flex; flex-wrap: wrap; gap: 6px; }
.field-tag {
  background: #dbeafe;
  color: #2563eb;
  padding: 2px 10px;
  border-radius: 12px;
  font-size: 12px;
}
.error-msg {
  margin-top: 16px;
  padding: 12px;
  background: #fef2f2;
  color: #dc2626;
  border-radius: 8px;
  font-size: 13px;
}
</style>
