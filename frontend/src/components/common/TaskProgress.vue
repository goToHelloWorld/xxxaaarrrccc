<template>
  <div v-if="task.status !== 'idle'" class="task-progress" :class="`task-${task.status}`">
    <div class="task-progress-header">
      <span class="task-progress-name">{{ task.taskName }}</span>
      <span class="task-progress-phase">{{ task.phaseLabel }}</span>
      <span class="task-progress-status" :class="`status-${isPaused ? 'paused' : task.status}`">
        {{ isPaused ? '已暂停' : task.status === 'running' ? '进行中' : task.status === 'done' ? '已完成' : '失败' }}
      </span>
    </div>
    <div class="task-progress-bar-wrap">
      <div
        class="task-progress-bar-fill"
        :class="isPaused ? 'fill-paused' : `fill-${task.status}`"
        :style="{ width: (task.status === 'error' ? 100 : task.progress) + '%' }"
      ></div>
    </div>
    <div class="task-progress-info">
      <span class="task-progress-text">{{ task.statusText }}</span>
      <span v-if="isPaused" class="task-progress-paused-icon">⏸</span>
      <span v-else-if="task.status === 'running'" class="task-progress-pct">{{ task.progress }}%</span>
      <span v-else-if="task.status === 'done'" class="task-progress-done-icon">✓</span>
      <span v-else-if="task.status === 'error'" class="task-progress-error-icon">✕</span>
    </div>
    <div v-if="task.status === 'error' && task.error" class="task-progress-error">
      <span class="task-error-msg">{{ task.error }}</span>
      <button class="task-retry-btn" @click="$emit('retry')">重新执行</button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  task: { type: Object, required: true },
})
defineEmits(['retry'])

const isPaused = computed(() =>
  !props.task.running && props.task.status === 'running' && !props.task.error
)
</script>

<style scoped>
.task-progress {
  margin-top: 10px;
  padding: 12px 14px;
  border-radius: var(--radius);
  border: 1px solid var(--border);
  background: var(--surface-alt);
}
.task-progress.task-done {
  border-color: var(--success);
}
.task-progress.task-error {
  border-color: var(--danger);
}

.task-progress-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}
.task-progress-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--text);
}
.task-progress-phase {
  font-size: 11px;
  color: var(--text-muted);
  padding: 1px 8px;
  border-radius: 10px;
  background: var(--bg);
  border: 1px solid var(--border-light);
}
.task-progress-status {
  margin-left: auto;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 10px;
}
.task-progress-status.status-running {
  color: var(--accent);
  background: var(--accent-light);
}
.task-progress-status.status-done {
  color: var(--success);
  background: var(--success-bg);
}
.task-progress-status.status-error {
  color: var(--danger);
  background: var(--danger-bg);
}
.task-progress-status.status-paused {
  color: var(--warning);
  background: var(--warning-bg);
}

.task-progress-bar-wrap {
  width: 100%;
  height: 6px;
  background: var(--bg);
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 6px;
}
.task-progress-bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.4s ease;
  background: var(--accent);
}
.fill-done {
  background: var(--success);
}
.fill-error {
  background: var(--danger);
}
.fill-paused {
  background: var(--warning);
  opacity: 0.6;
}

.task-progress-info {
  display: flex;
  align-items: center;
  gap: 8px;
}
.task-progress-text {
  font-size: 11px;
  color: var(--text-secondary);
}
.task-progress-pct {
  margin-left: auto;
  font-size: 12px;
  font-weight: 700;
  color: var(--accent);
  font-variant-numeric: tabular-nums;
}
.task-progress-done-icon {
  margin-left: auto;
  color: var(--success);
  font-weight: 700;
  font-size: 14px;
}
.task-progress-error-icon {
  margin-left: auto;
  color: var(--danger);
  font-weight: 700;
  font-size: 14px;
}
.task-progress-paused-icon {
  margin-left: auto;
  color: var(--warning);
  font-size: 13px;
}

.task-progress-error {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--border-light);
  display: flex;
  align-items: center;
  gap: 10px;
}
.task-error-msg {
  flex: 1;
  font-size: 12px;
  color: var(--danger);
}
.task-retry-btn {
  padding: 4px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition);
}
.task-retry-btn:hover {
  border-color: var(--accent);
  color: var(--accent);
}
</style>
