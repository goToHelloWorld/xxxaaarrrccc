<template>
  <div class="card">
    <div class="card-header">
      <span class="card-header-title">测评任务记录</span>
      <button class="btn btn-xs btn-outline" @click="refresh">刷新</button>
    </div>
    <div class="card-body" style="padding:8px 12px;">
      <div v-if="!tasks.length" class="eval-empty" style="padding:20px;">
        <div class="eval-empty-desc">暂无测评记录</div>
      </div>
      <div v-else class="task-list">
        <div v-for="task in tasks" :key="task.id" class="task-item" :class="{ 'task-active': task.id === activeTaskId }">
          <div class="task-main">
            <div class="task-top">
              <span class="task-model">{{ task.modelName || '--' }}</span>
              <span class="badge" :class="task.status === 'completed' ? 'badge-ok' : 'badge-info'">
                {{ task.status === 'completed' ? '已完成' : '进行中' }}
              </span>
            </div>
            <div class="task-meta">
              <span>{{ task.datasetName }}</span>
              <span class="task-sep">·</span>
              <span>{{ task.evaluatedSamples || 0 }} / {{ task.totalSamples }} 已评测</span>
              <span class="task-sep">·</span>
              <span>{{ task.createdAt ? task.createdAt.slice(0, 16).replace('T', ' ') : '' }}</span>
            </div>
            <div class="task-progress">
              <div class="progress-track">
                <div class="progress-fill" :style="{ width: taskProgress(task) + '%' }"></div>
              </div>
            </div>
          </div>
          <div class="task-actions">
            <button class="btn btn-xs btn-outline" @click="$emit('retest', task)" title="使用该模型配置进行复测">
              复测
            </button>
            <button
              v-if="task.status !== 'completed'"
              class="btn btn-xs btn-primary"
              @click="$emit('complete', task)"
              title="标记为已完成">
              完成
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

defineProps({
  activeTaskId: { type: String, default: '' },
})

const emit = defineEmits(['retest', 'complete'])

const tasks = ref([])

function taskProgress(task) {
  if (!task.totalSamples) return 0
  return Math.round((task.evaluatedSamples || 0) / task.totalSamples * 100)
}

async function refresh() {
  try {
    const res = await fetch('/api/tasks')
    const data = await res.json()
    if (data.code === 200) {
      tasks.value = (data.data || []).reverse()
    }
  } catch (e) { /* ignore */ }
}

onMounted(refresh)
</script>

<style scoped>
.task-list { display: flex; flex-direction: column; gap: 6px; max-height: 260px; overflow-y: auto; }
.task-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 10px; border-radius: 8px;
  border: 1px solid var(--border-subtle); background: var(--bg-base);
  transition: border-color var(--fast);
}
.task-item:hover { border-color: var(--border-hover); }
.task-active { border-color: var(--accent); background: var(--accent-soft); }
.task-main { flex: 1; min-width: 0; }
.task-top { display: flex; align-items: center; gap: 8px; margin-bottom: 2px; }
.task-model { font-size: 12px; font-weight: 600; color: var(--text); }
.task-meta { font-size: 10.5px; color: var(--text-muted); display: flex; gap: 4px; align-items: center; }
.task-sep { opacity: .4; }
.task-progress { margin-top: 4px; }
.progress-track { height: 4px; background: var(--bg-card); border-radius: 2px; overflow: hidden; }
.progress-fill { height: 100%; background: var(--accent); border-radius: 2px; transition: width .3s ease; }
.task-actions { display: flex; gap: 4px; flex-shrink: 0; }
</style>
