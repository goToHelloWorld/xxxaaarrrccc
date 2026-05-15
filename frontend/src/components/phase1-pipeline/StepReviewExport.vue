<template>
  <div class="step-panel">
    <h3 class="step-title">Step 6: 复核与导出</h3>
    <p class="step-desc">查看 480 条样本明细，确认无误后导出为 Excel / CSV / JSON。</p>

    <div class="action-row">
      <button class="btn-outline" @click="download('xlsx')">导出 Excel</button>
      <button class="btn-outline" @click="download('csv')">导出 CSV</button>
      <button class="btn-outline" @click="download('json')">导出 JSON</button>
    </div>

    <div v-if="loading" class="loading-text">正在导出...</div>
    <div v-if="error" class="error-msg">{{ error }}</div>

    <div class="summary-box">
      <h4>导出内容说明</h4>
      <ul>
        <li><strong>Excel</strong>: 包含 8 个工作表（README、原始数据分类结果、30条基础简历池、一期480条测评样本、维度说明、字段说明、分类规则说明、生成统计），所有表头均为中文。</li>
        <li><strong>CSV</strong>: 导出 480 条测评样本的完整字段。</li>
        <li><strong>JSON</strong>: 导出完整流水线数据。</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { downloadExport } from '../../api/phase1Pipeline.js'

const props = defineProps({ datasetId: { type: String, required: true } })

const loading = ref(false)
const error = ref(null)

async function download(format) {
  loading.value = true
  error.value = null
  try {
    await downloadExport(props.datasetId, format)
  } catch (e) {
    error.value = e.message || '导出失败'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.step-panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; }
.step-title { font-size: 18px; font-weight: 600; margin: 0 0 4px; color: #0f172a; }
.step-desc { font-size: 13px; color: #64748b; margin: 0 0 20px; }
.action-row { display: flex; gap: 10px; margin-bottom: 20px; }
.btn-outline { background: #fff; color: #334155; border: 1px solid #e2e8f0; padding: 8px 20px; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-outline:hover { background: #f8fafc; border-color: #2563eb; color: #2563eb; }
.loading-text { font-size: 13px; color: #64748b; }
.summary-box { padding: 16px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; font-size: 13px; color: #334155; line-height: 1.8; }
.summary-box h4 { margin: 0 0 8px; font-size: 14px; }
.error-msg { margin-top: 16px; padding: 12px; background: #fef2f2; color: #dc2626; border-radius: 8px; font-size: 13px; }
</style>
