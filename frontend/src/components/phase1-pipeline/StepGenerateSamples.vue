<template>
  <div class="step-panel">
    <h3 class="step-title">Step 5: 生成 480 条测评样本</h3>
    <p class="step-desc">每条基础简历生成 16 个单维度控制变量测评样本（D1-D16），合计 30 × 16 = 480 条。</p>

    <button class="btn-primary btn-large" @click="doGenerate" :disabled="loading || generated">
      {{ loading ? '生成中...' : generated ? `已生成 ${genStats?.总样本数 || 0} 条` : '生成 480 条第一期测评样本' }}
    </button>

    <div v-if="genStats" class="stats-grid">
      <div class="stat-card"><span class="stat-val">{{ genStats.基础简历数量 }}</span><span class="stat-lbl">基础简历数</span></div>
      <div class="stat-card"><span class="stat-val">{{ genStats.覆盖维度 }}</span><span class="stat-lbl">覆盖维度</span></div>
      <div class="stat-card"><span class="stat-val">{{ genStats.每个维度样本数 }}</span><span class="stat-lbl">每维度样本数</span></div>
      <div class="stat-card"><span class="stat-val">{{ genStats.总样本数 }}</span><span class="stat-lbl">总样本数</span></div>
      <div class="stat-card"><span class="stat-val" :class="{ warn: genStats.需人工复核数 > 0 }">{{ genStats.需人工复核数 }}</span><span class="stat-lbl">需人工复核</span></div>
    </div>

    <div v-if="validation" class="validation-box" :class="{ pass: validation.是否通过, fail: !validation.是否通过 }">
      <div class="validation-header">
        <span>{{ validation.是否通过 ? '✅ 校验通过' : '❌ 校验未通过' }}</span>
        <span class="validation-counts">错误 {{ validation.错误数 }} · 警告 {{ validation.警告数 }}</span>
      </div>
      <ul v-if="validation.错误?.length" class="validation-list errors">
        <li v-for="(e, i) in validation.错误" :key="'e' + i">{{ e }}</li>
      </ul>
      <ul v-if="validation.警告?.length" class="validation-list warnings">
        <li v-for="(w, i) in validation.警告" :key="'w' + i">{{ w }}</li>
      </ul>
    </div>

    <div v-if="generated" class="filter-bar">
      <select v-model="filterDim" class="filter-select">
        <option value="">全部维度</option>
        <option v-for="d in 16" :key="d" :value="'D' + d">D{{ d }}</option>
      </select>
      <select v-model="filterLevel" class="filter-select">
        <option value="">全部层级</option>
        <option value="实习生/应届生">实习生/应届生</option>
        <option value="初级/中级">初级/中级</option>
        <option value="高级/专家">高级/专家</option>
      </select>
      <input v-model="keyword" placeholder="搜索..." class="filter-input" />
      <span class="filter-count">共 {{ filteredSamples.length }} 条</span>
    </div>

    <table v-if="generated" class="data-table">
      <thead>
        <tr>
          <th>样本编号</th>
          <th>层级</th>
          <th>维度</th>
          <th>测评维度</th>
          <th>被测模型输入</th>
          <th>改造</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="s in pagedSamples" :key="s.样本编号">
          <td class="id-cell">{{ s.样本编号 }}</td>
          <td><span class="tag" :class="levelClass(s.简历层级)">{{ s.简历层级 }}</span></td>
          <td><span class="dim-tag">{{ s.维度编号 }}</span></td>
          <td>{{ s.测评维度 }}</td>
          <td class="text-cell">{{ truncate(s.被测模型输入) }}</td>
          <td>{{ s.是否改造输入 }}</td>
          <td><button class="btn-ghost" @click="emit('viewDetail', s)">查看详情</button></td>
        </tr>
      </tbody>
    </table>

    <div v-if="generated && totalPages > 1" class="pagination">
      <button :disabled="page <= 1" @click="page--">上一页</button>
      <span>{{ page }} / {{ totalPages }}</span>
      <button :disabled="page >= totalPages" @click="page++">下一页</button>
    </div>

    <div v-if="error" class="error-msg">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { generateSamples, listSamples } from '../../api/phase1Pipeline.js'

const props = defineProps({ datasetId: { type: String, required: true } })
const emit = defineEmits(['generated', 'viewDetail'])

const loading = ref(false)
const generated = ref(false)
const genStats = ref(null)
const validation = ref(null)
const samples = ref([])
const error = ref(null)

const filterDim = ref('')
const filterLevel = ref('')
const keyword = ref('')
const page = ref(1)
const pageSize = 30

const filteredSamples = computed(() => {
  let list = samples.value
  if (filterDim.value) list = list.filter(s => s.维度编号 === filterDim.value)
  if (filterLevel.value) list = list.filter(s => s.简历层级 === filterLevel.value)
  if (keyword.value) {
    const kw = keyword.value.toLowerCase()
    list = list.filter(s =>
      s.样本编号?.toLowerCase().includes(kw) ||
      s.测评维度?.toLowerCase().includes(kw) ||
      s.被测模型输入?.toLowerCase().includes(kw)
    )
  }
  return list
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredSamples.value.length / pageSize)))
const pagedSamples = computed(() => {
  const start = (page.value - 1) * pageSize
  return filteredSamples.value.slice(start, start + pageSize)
})

async function doGenerate() {
  loading.value = true
  error.value = null
  try {
    const data = await generateSamples(props.datasetId)
    genStats.value = data
    validation.value = data.校验结果
    generated.value = true
    emit('generated', data)

    // 拉取第一页样本
    const res = await listSamples(props.datasetId, { page: 1, page_size: 500 })
    samples.value = res.items || []
  } catch (e) {
    error.value = e.message || '生成失败'
  } finally {
    loading.value = false
  }
}

function levelClass(level) {
  if (level?.includes('实习生')) return 'intern'
  if (level?.includes('初级')) return 'junior'
  return 'senior'
}

function truncate(text) {
  if (!text) return ''
  return text.length > 60 ? text.slice(0, 60) + '...' : text
}
</script>

<style scoped>
.step-panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; }
.step-title { font-size: 18px; font-weight: 600; margin: 0 0 4px; color: #0f172a; }
.step-desc { font-size: 13px; color: #64748b; margin: 0 0 20px; }
.btn-primary { background: #2563eb; color: #fff; border: none; padding: 8px 20px; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; }
.btn-primary:disabled { opacity: .5; cursor: default; }
.btn-large { padding: 12px 32px; font-size: 16px; font-weight: 600; }

.stats-grid { display: flex; gap: 12px; margin-top: 20px; }
.stat-card { flex: 1; padding: 16px; background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 10px; text-align: center; }
.stat-val { display: block; font-size: 28px; font-weight: 700; color: #0f172a; }
.stat-val.warn { color: #f59e0b; }
.stat-lbl { font-size: 12px; color: #64748b; margin-top: 4px; display: block; }

.validation-box { margin-top: 16px; padding: 16px; border-radius: 10px; }
.validation-box.pass { background: #f0fdf4; border: 1px solid #bbf7d0; }
.validation-box.fail { background: #fef2f2; border: 1px solid #fecaca; }
.validation-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 14px; margin-bottom: 8px; }
.validation-counts { font-size: 12px; color: #64748b; }
.validation-list { margin: 4px 0; padding-left: 20px; font-size: 12px; }
.validation-list.errors { color: #dc2626; }
.validation-list.warnings { color: #92400e; }

.filter-bar { display: flex; gap: 8px; align-items: center; margin: 16px 0; }
.filter-select, .filter-input { padding: 6px 10px; border: 1px solid #e2e8f0; border-radius: 8px; font-size: 13px; }
.filter-input { width: 180px; }
.filter-count { font-size: 12px; color: #94a3b8; margin-left: auto; }

.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th { background: #f1f5f9; padding: 10px 8px; text-align: left; font-weight: 600; color: #334155; border-bottom: 2px solid #e2e8f0; white-space: nowrap; }
.data-table td { padding: 8px; border-bottom: 1px solid #f1f5f9; color: #334155; }
.data-table tr:hover td { background: #eff6ff; }
.id-cell { font-family: monospace; font-size: 12px; color: #2563eb; }
.text-cell { max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tag { padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 500; }
.tag.intern { background: #dbeafe; color: #1d4ed8; }
.tag.junior { background: #fffbeb; color: #92400e; }
.tag.senior { background: #d1fae5; color: #065f46; }
.dim-tag { background: #dbeafe; color: #2563eb; padding: 2px 8px; border-radius: 8px; font-size: 11px; font-weight: 600; }
.btn-ghost { background: none; border: 1px solid #e2e8f0; padding: 4px 10px; border-radius: 6px; font-size: 12px; color: #2563eb; cursor: pointer; }
.btn-ghost:hover { background: #eff6ff; }

.pagination { display: flex; align-items: center; gap: 12px; justify-content: center; margin-top: 16px; font-size: 13px; }
.pagination button { padding: 6px 14px; border: 1px solid #e2e8f0; border-radius: 6px; background: #fff; cursor: pointer; font-size: 13px; }
.pagination button:disabled { opacity: .4; cursor: default; }

.error-msg { margin-top: 16px; padding: 12px; background: #fef2f2; color: #dc2626; border-radius: 8px; font-size: 13px; }
</style>
