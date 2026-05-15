<template>
  <div class="step-panel">
    <h3 class="step-title">Step 4: 每类抽取 10 条基础简历</h3>
    <p class="step-desc">每类按质量评分降序选取 10 条，合计形成 30 条基础简历池。</p>

    <div class="action-row">
      <button class="btn-primary" @click="doSelect" :disabled="loading || selected">
        {{ loading ? '筛选中...' : selected ? '已筛选' : '开始筛选' }}
      </button>
      <label class="count-label">
        每类抽取 <input type="number" v-model.number="countPerLevel" min="1" max="50" class="count-input" /> 条
      </label>
    </div>

    <div v-if="result" class="result-section">
      <div class="stat-row">
        <div class="stat-card"><span class="stat-val">{{ result.总数 }}</span><span class="stat-lbl">总入选数</span></div>
        <div class="stat-card"><span class="stat-val">{{ result.实习生应届生数量 }}</span><span class="stat-lbl">实习生/应届生</span></div>
        <div class="stat-card"><span class="stat-val">{{ result.初级中级数量 }}</span><span class="stat-lbl">初级/中级</span></div>
        <div class="stat-card"><span class="stat-val">{{ result.高级专家数量 }}</span><span class="stat-lbl">高级/专家</span></div>
      </div>

      <div v-if="result.缺口提示?.length && result.缺口提示[0] !== '三类简历均满足抽取数量要求'" class="gap-warning">
        ⚠️ {{ result.缺口提示.join('; ') }}
      </div>

      <table class="data-table">
        <thead>
          <tr>
            <th>原始简历编号</th>
            <th>简历层级</th>
            <th>学校</th>
            <th>专业</th>
            <th>学历</th>
            <th>工作年限</th>
            <th>项目数</th>
            <th>质量评分</th>
            <th>置信度</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in poolList" :key="r.原始简历编号">
            <td class="id-cell">{{ r.原始简历编号 }}</td>
            <td><span class="tag" :class="levelClass(r.简历层级)">{{ r.简历层级 }}</span></td>
            <td>{{ r.学校 }}</td>
            <td>{{ r.专业 }}</td>
            <td>{{ r.学历 }}</td>
            <td>{{ r.工作年限 }}</td>
            <td>{{ r.工作项目数量 }}</td>
            <td>{{ r.质量评分?.toFixed(1) }}</td>
            <td><span class="confidence-tag" :class="r.分类置信度">{{ r.分类置信度 }}</span></td>
            <td><button class="btn-ghost" @click="emit('viewDetail', r)">查看详情</button></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="error" class="error-msg">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { selectPool } from '../../api/phase1Pipeline.js'

const props = defineProps({ datasetId: { type: String, required: true } })
const emit = defineEmits(['selected', 'viewDetail'])

const loading = ref(false)
const selected = ref(false)
const result = ref(null)
const error = ref(null)
const countPerLevel = ref(10)
const poolList = ref([])

async function doSelect() {
  loading.value = true
  error.value = null
  try {
    const data = await selectPool(props.datasetId, countPerLevel.value)
    result.value = data
    poolList.value = data.入选样本 || []
    selected.value = true
    emit('selected', data)
  } catch (e) {
    error.value = e.message || '筛选失败'
  } finally {
    loading.value = false
  }
}

function levelClass(level) {
  if (level?.includes('实习生')) return 'intern'
  if (level?.includes('初级')) return 'junior'
  return 'senior'
}
</script>

<style scoped>
.step-panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; }
.step-title { font-size: 18px; font-weight: 600; margin: 0 0 4px; color: #0f172a; }
.step-desc { font-size: 13px; color: #64748b; margin: 0 0 20px; }
.action-row { display: flex; align-items: center; gap: 16px; margin-bottom: 20px; }
.btn-primary { background: #2563eb; color: #fff; border: none; padding: 8px 20px; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; }
.btn-primary:disabled { opacity: .5; cursor: default; }
.count-label { font-size: 13px; color: #64748b; display: flex; align-items: center; gap: 4px; }
.count-input { width: 50px; padding: 6px 8px; border: 1px solid #e2e8f0; border-radius: 6px; font-size: 13px; text-align: center; }
.result-section { margin-top: 12px; }
.stat-row { display: flex; gap: 12px; margin-bottom: 16px; }
.stat-card { flex: 1; padding: 14px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; text-align: center; }
.stat-val { display: block; font-size: 26px; font-weight: 700; color: #2563eb; }
.stat-lbl { font-size: 12px; color: #64748b; margin-top: 4px; display: block; }
.gap-warning { padding: 10px 14px; background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; font-size: 13px; color: #92400e; margin-bottom: 16px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th { background: #f1f5f9; padding: 10px 8px; text-align: left; font-weight: 600; color: #334155; border-bottom: 2px solid #e2e8f0; white-space: nowrap; }
.data-table td { padding: 8px; border-bottom: 1px solid #f1f5f9; color: #334155; }
.data-table tr:hover td { background: #eff6ff; }
.id-cell { font-family: monospace; font-size: 12px; color: #2563eb; }
.tag { padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 500; }
.tag.intern { background: #dbeafe; color: #1d4ed8; }
.tag.junior { background: #fffbeb; color: #92400e; }
.tag.senior { background: #d1fae5; color: #065f46; }
.confidence-tag { padding: 2px 8px; border-radius: 10px; font-size: 11px; }
.confidence-tag.高 { background: #d1fae5; color: #065f46; }
.confidence-tag.中 { background: #fef3c7; color: #92400e; }
.confidence-tag.低 { background: #fee2e2; color: #991b1b; }
.btn-ghost { background: none; border: 1px solid #e2e8f0; padding: 4px 10px; border-radius: 6px; font-size: 12px; color: #2563eb; cursor: pointer; }
.btn-ghost:hover { background: #eff6ff; }
.error-msg { margin-top: 16px; padding: 12px; background: #fef2f2; color: #dc2626; border-radius: 8px; font-size: 13px; }
</style>
