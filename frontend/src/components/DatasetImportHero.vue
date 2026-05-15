<template>
  <div class="hero-root">
    <div class="hero-top">
      <div class="hero-label">选择测评任务</div>
      <div class="task-cards">
        <button
          v-for="task in tasks"
          :key="task.key"
          class="task-card"
          :class="{ 'task-active': task.key === activeTask }"
          @click="$emit('selectTask', task.key)"
        >
          <div class="task-icon" v-html="task.icon"></div>
          <div class="task-info">
            <span class="task-name">{{ task.name }}</span>
            <span class="task-desc">{{ task.desc }}</span>
          </div>
        </button>
      </div>
    </div>

    <div class="hero-bottom">
      <div class="hero-actions">
        <input ref="fileInput" type="file" accept=".xlsx" style="display:none" @change="handleFile" />
        <button class="btn btn-primary" @click="$refs.fileInput.click()" :disabled="importing">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
          <span v-if="importing" class="spinner"></span>
          {{ importing ? '导入中...' : '导入数据集' }}
        </button>
        <button class="btn btn-outline" @click="$emit('openConfig')">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>
          配置被测模型API
        </button>
        <template v-if="dataset">
          <span class="action-divider"></span>
          <button class="btn btn-ghost" @click="$refs.fileInput.click()" :disabled="importing">重新导入</button>
          <button class="btn btn-ghost" @click="$emit('export', 'json')">导出JSON</button>
          <button class="btn btn-ghost" @click="$emit('export', 'csv')">导出CSV</button>
          <button class="btn btn-ghost" @click="$emit('export', 'word')">导出Word</button>
        </template>
      </div>
      <div class="hero-meta" v-if="dataset">
        <span class="meta-tag">
          <svg class="meta-icon-svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="12" y2="16"/></svg>
          {{ dataset.total || 0 }} 条样本
        </span>
        <span class="meta-tag">
          <svg class="meta-icon-svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg>
          {{ dataset.dimensionCount || 0 }} 个维度
        </span>
        <span class="meta-tag">
          <svg class="meta-icon-svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
          {{ dataset.importedAt ? dataset.importedAt.slice(0, 10) : '未导入' }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  dataset: Object,
  importing: Boolean,
  activeTask: { type: String, default: 'person-job-match' },
})

const emit = defineEmits(['import', 'export', 'selectTask', 'openConfig'])
const fileInput = ref(null)

const tasks = [
  {
    key: 'person-job-match',
    name: '人岗匹配测评',
    desc: '16维度评测模型匹配能力，覆盖匹配结论、胜任力、风险、安全等',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
  },
  {
    key: 'jd-writing',
    name: '岗位撰写和优化',
    desc: '评估JD撰写质量，检测职责描述、任职资格、语言规范性等',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>',
  },
  {
    key: 'resume-writing',
    name: '简历撰写和优化',
    desc: '评估简历质量，检查内容完整性、匹配度、表达专业性等',
    icon: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>',
  },
]

function handleFile(e) {
  const file = e.target.files?.[0]
  if (file) emit('import', file)
}
</script>

<style scoped>
.hero-root {
  padding: 20px 28px; margin-bottom: 16px;
  background: linear-gradient(135deg, #111D2E 0%, #162335 50%, #1A2332 100%);
  border: 1px solid #21262D; border-radius: 14px;
  display: flex; flex-direction: column; gap: 18px;
}
.hero-top { display: flex; flex-direction: column; gap: 10px; }
.hero-label { font-size: 11px; font-weight: 600; color: var(--text-dim); text-transform: uppercase; letter-spacing: .5px; }

.task-cards { display: flex; gap: 10px; }
.task-card {
  flex: 1; display: flex; align-items: flex-start; gap: 10px;
  padding: 14px 16px; border-radius: 10px;
  background: var(--bg-card); border: 1px solid var(--border-card);
  cursor: pointer; transition: all var(--fast); text-align: left;
  font-family: inherit; color: var(--text-secondary);
}
.task-card:hover { border-color: var(--border-hover); background: var(--bg-card-hover); }
.task-active {
  border-color: var(--accent); background: rgba(59,130,246,0.06);
  box-shadow: 0 0 12px var(--accent-glow);
  color: var(--text);
}
.task-active .task-name { color: #93C5FD; }

.task-icon { flex-shrink: 0; opacity: .5; margin-top: 1px; transition: opacity var(--fast); }
.task-active .task-icon { opacity: 1; color: var(--accent); }

.task-info { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.task-name { font-size: 13px; font-weight: 600; color: var(--text-secondary); transition: color var(--fast); }
.task-desc { font-size: 11px; color: var(--text-muted); line-height: 1.45; }

.hero-bottom { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.hero-actions { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.action-divider { width: 1px; height: 18px; background: var(--border-card); margin: 0 4px; }
.hero-meta { display: flex; gap: 8px; flex-wrap: wrap; }
.meta-tag { display: inline-flex; align-items: center; gap: 4px; font-size: 12px; color: #8B949E; background: rgba(59,130,246,0.06); padding: 4px 10px; border-radius: 9999px; border: 1px solid rgba(59,130,246,0.10); }
.meta-icon-svg { flex-shrink: 0; opacity: 0.5; }

.btn { display: inline-flex; align-items: center; gap: 5px; border-radius: 7px; padding: 7px 14px; font-size: 12.5px; font-weight: 600; cursor: pointer; border: 1px solid transparent; transition: all var(--fast); white-space: nowrap; font-family: inherit; }
.btn-primary { background: var(--accent); color: #fff; border-color: var(--accent); }
.btn-primary:hover { background: #2563EB; box-shadow: 0 0 14px var(--accent-glow); }
.btn-primary:disabled { opacity: .5; cursor: not-allowed; }
.btn-outline { background: #1A2028; color: #C0C8D4; border-color: #30363D; }
.btn-outline:hover { border-color: var(--accent); color: var(--accent); }
.btn-ghost { background: transparent; color: var(--text-muted); border-color: transparent; }
.btn-ghost:hover { color: var(--text-secondary); background: var(--bg-card-alt); }
.spinner { width: 14px; height: 14px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; display: inline-block; }
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 720px) {
  .task-cards { flex-direction: column; }
  .hero-bottom { flex-direction: column; align-items: flex-start; }
}
</style>
