<template>
  <div class="step-panel">
    <h3 class="step-title">Step 2: 数据解析与清洗</h3>
    <p class="step-desc">从原始输入中提取岗位需求、候选人简历，并标准化为统一基础简历对象。</p>

    <button class="btn-primary" @click="doParse" :disabled="loading || parsed">
      {{ loading ? '解析中...' : parsed ? '已解析' : '开始解析' }}
    </button>

    <div v-if="result" class="result-section">
      <div class="stat-row">
        <div class="stat-card"><span class="stat-val">{{ result.resume_count }}</span><span class="stat-lbl">解析成功</span></div>
        <div class="stat-card"><span class="stat-val warn">0</span><span class="stat-lbl">解析失败</span></div>
        <div class="stat-card"><span class="stat-val">{{ emptyCount }}</span><span class="stat-lbl">字段待补充</span></div>
      </div>

      <table class="data-table" v-if="preview.length">
        <thead>
          <tr>
            <th>原始简历编号</th>
            <th>学校</th>
            <th>专业</th>
            <th>学历</th>
            <th>工作年限</th>
            <th>项目数</th>
            <th>技能工具</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in preview" :key="r.原始简历编号">
            <td class="id-cell">{{ r.原始简历编号 }}</td>
            <td>{{ r.学校 }}</td>
            <td>{{ r.专业 }}</td>
            <td>{{ r.学历 }}</td>
            <td>{{ r.工作年限 }}</td>
            <td>{{ r.工作项目数量 }}</td>
            <td class="skills-cell">{{ truncate(r.技能工具) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="error" class="error-msg">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { parseResumes } from '../../api/phase1Pipeline.js'

const props = defineProps({ datasetId: { type: String, required: true } })
const emit = defineEmits(['parsed'])

const loading = ref(false)
const parsed = ref(false)
const result = ref(null)
const error = ref(null)

const preview = computed(() => result.value?.preview || [])
const emptyCount = computed(() => {
  if (!result.value?.preview) return 0
  return result.value.preview.filter(r =>
    r.学校 === '未提供' || r.专业 === '未提供' || r.工作年限 === '未提供'
  ).length
})

async function doParse() {
  loading.value = true
  error.value = null
  try {
    const data = await parseResumes(props.datasetId)
    result.value = data
    parsed.value = true
    emit('parsed', data)
  } catch (e) {
    error.value = e.message || '解析失败'
  } finally {
    loading.value = false
  }
}

function truncate(text) {
  if (!text) return ''
  return text.length > 40 ? text.slice(0, 40) + '...' : text
}
</script>

<style scoped>
.step-panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; }
.step-title { font-size: 18px; font-weight: 600; margin: 0 0 4px; color: #0f172a; }
.step-desc { font-size: 13px; color: #64748b; margin: 0 0 20px; }
.btn-primary { background: #2563eb; color: #fff; border: none; padding: 8px 20px; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; }
.btn-primary:disabled { opacity: .5; cursor: default; }
.result-section { margin-top: 20px; }
.stat-row { display: flex; gap: 12px; margin-bottom: 20px; }
.stat-card { flex: 1; padding: 16px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; text-align: center; }
.stat-val { display: block; font-size: 26px; font-weight: 700; color: #10b981; }
.stat-val.warn { color: #f59e0b; }
.stat-lbl { font-size: 12px; color: #64748b; margin-top: 4px; display: block; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th { background: #f1f5f9; padding: 10px 12px; text-align: left; font-weight: 600; color: #334155; border-bottom: 2px solid #e2e8f0; }
.data-table td { padding: 8px 12px; border-bottom: 1px solid #f1f5f9; color: #334155; }
.data-table tr:hover td { background: #eff6ff; }
.id-cell { font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #2563eb; }
.skills-cell { max-width: 160px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.error-msg { margin-top: 16px; padding: 12px; background: #fef2f2; color: #dc2626; border-radius: 8px; font-size: 13px; }
</style>
