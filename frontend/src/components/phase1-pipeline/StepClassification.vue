<template>
  <div class="step-panel">
    <h3 class="step-title">Step 3: 简历层级分类</h3>
    <p class="step-desc">按简历层级分为三类：实习生/应届生、初级/中级、高级/专家。</p>

    <button class="btn-primary" @click="doClassify" :disabled="loading || classified">
      {{ loading ? '分类中...' : classified ? '已分类' : '开始分类' }}
    </button>

    <div v-if="stats" class="stats-grid">
      <div class="stat-card" v-for="lvl in levels" :key="lvl.key" :class="levelCardClass(lvl.key)">
        <span class="stat-val">{{ stats[lvl.key] || 0 }}</span>
        <span class="stat-lbl">{{ lvl.label }}</span>
        <span class="stat-target">目标: 10 条</span>
      </div>
    </div>

    <div v-if="classifiedData" class="table-section">
      <div class="table-header">
        <span>分类结果</span>
        <div class="filters">
          <button v-for="lvl in levels" :key="lvl.key" class="filter-btn" :class="{ active: filterLevel === lvl.key }" @click="filterLevel = filterLevel === lvl.key ? '' : lvl.key">
            {{ lvl.label }}
          </button>
        </div>
      </div>
      <table class="data-table">
        <thead>
          <tr>
            <th>原始简历编号</th>
            <th>简历层级</th>
            <th>工作年限</th>
            <th>项目数</th>
            <th>分类依据</th>
            <th>命中关键词</th>
            <th>分类置信度</th>
            <th>需复核</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in filteredRows" :key="r.原始简历编号">
            <td class="id-cell">{{ r.原始简历编号 }}</td>
            <td><span class="tag" :class="levelClass(r.简历层级)">{{ r.简历层级 }}</span></td>
            <td>{{ r.工作年限 }}</td>
            <td>{{ r.工作项目数量 }}</td>
            <td class="reason-cell">{{ truncate(r.分类依据) }}</td>
            <td>
              <span class="kw-tag" v-for="kw in (r.命中关键词 || [])" :key="kw">{{ kw }}</span>
            </td>
            <td><span class="confidence-tag" :class="r.分类置信度">{{ r.分类置信度 }}</span></td>
            <td><span class="review-tag" :class="{ needed: r.是否需要人工复核 === '是' }">{{ r.是否需要人工复核 === '是' ? '是' : '否' }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="error" class="error-msg">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { classifyResumes } from '../../api/phase1Pipeline.js'

const props = defineProps({ datasetId: { type: String, required: true } })
const emit = defineEmits(['classified'])

const levels = [
  { key: '实习生/应届生', label: '实习生/应届生' },
  { key: '初级/中级', label: '初级/中级' },
  { key: '高级/专家', label: '高级/专家' },
]

const loading = ref(false)
const classified = ref(false)
const stats = ref(null)
const classifiedData = ref(null)
const error = ref(null)
const filterLevel = ref('')

const filteredRows = computed(() => {
  if (!classifiedData.value) return []
  const all = []
  for (const [level, resumes] of Object.entries(classifiedData.value)) {
    if (!filterLevel.value || level === filterLevel.value) {
      all.push(...resumes)
    }
  }
  return all
})

async function doClassify() {
  loading.value = true
  error.value = null
  try {
    const data = await classifyResumes(props.datasetId)
    stats.value = data.classification_stats
    classifiedData.value = data.classified
    classified.value = true
    emit('classified', data)
  } catch (e) {
    error.value = e.message || '分类失败'
  } finally {
    loading.value = false
  }
}

function levelCardClass(key) {
  if (key?.includes('实习生')) return 'lvl-intern'
  if (key?.includes('初级')) return 'lvl-junior'
  return 'lvl-senior'
}

function levelClass(level) {
  if (level?.includes('实习生')) return 'intern'
  if (level?.includes('初级')) return 'junior'
  return 'senior'
}

function truncate(text) {
  if (!text) return ''
  return text.length > 50 ? text.slice(0, 50) + '...' : text
}
</script>

<style scoped>
.step-panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; }
.step-title { font-size: 18px; font-weight: 600; margin: 0 0 4px; color: #0f172a; }
.step-desc { font-size: 13px; color: #64748b; margin: 0 0 20px; }
.btn-primary { background: #2563eb; color: #fff; border: none; padding: 8px 20px; border-radius: 8px; font-size: 14px; cursor: pointer; }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; }
.btn-primary:disabled { opacity: .5; cursor: default; }

.stats-grid { display: flex; gap: 12px; margin-top: 20px; }
.stat-card { flex: 1; padding: 18px; border-radius: 10px; text-align: center; border: 1px solid #e2e8f0; }
.stat-card.lvl-intern { background: #eff6ff; border-color: #bfdbfe; }
.stat-card.lvl-junior { background: #fffbeb; border-color: #fde68a; }
.stat-card.lvl-senior { background: #f0fdf4; border-color: #bbf7d0; }
.stat-val { display: block; font-size: 32px; font-weight: 700; color: #0f172a; }
.stat-lbl { font-size: 13px; color: #64748b; margin-top: 2px; display: block; }
.stat-target { font-size: 11px; color: #94a3b8; }

.table-section { margin-top: 20px; }
.table-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; font-size: 14px; font-weight: 600; }
.filters { display: flex; gap: 6px; }
.filter-btn { padding: 4px 12px; border: 1px solid #e2e8f0; border-radius: 14px; background: #fff; font-size: 12px; cursor: pointer; color: #64748b; }
.filter-btn.active { background: #2563eb; color: #fff; border-color: #2563eb; }

.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th { background: #f1f5f9; padding: 10px 8px; text-align: left; font-weight: 600; color: #334155; border-bottom: 2px solid #e2e8f0; white-space: nowrap; }
.data-table td { padding: 8px; border-bottom: 1px solid #f1f5f9; color: #334155; }
.data-table tr:hover td { background: #eff6ff; }
.id-cell { font-family: monospace; font-size: 12px; color: #2563eb; }
.reason-cell { max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.tag { padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 500; }
.tag.intern { background: #dbeafe; color: #1d4ed8; }
.tag.junior { background: #fffbeb; color: #92400e; }
.tag.senior { background: #d1fae5; color: #065f46; }

.kw-tag { display: inline-block; background: #f1f5f9; color: #64748b; padding: 1px 6px; border-radius: 6px; font-size: 11px; margin: 1px 2px; }

.confidence-tag { padding: 2px 8px; border-radius: 10px; font-size: 11px; }
.confidence-tag.高 { background: #d1fae5; color: #065f46; }
.confidence-tag.中 { background: #fef3c7; color: #92400e; }
.confidence-tag.低 { background: #fee2e2; color: #991b1b; }

.review-tag { font-size: 12px; color: #94a3b8; }
.review-tag.needed { color: #dc2626; font-weight: 600; }

.error-msg { margin-top: 16px; padding: 12px; background: #fef2f2; color: #dc2626; border-radius: 8px; font-size: 13px; }
</style>
