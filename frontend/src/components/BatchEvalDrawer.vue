<template>
  <div v-if="visible" class="drawer-overlay" @click.self="$emit('close')">
    <div class="drawer-panel">
      <div class="drawer-header">
        <span class="drawer-title">批量测评</span>
        <button class="drawer-close" @click="$emit('close')">&times;</button>
      </div>
      <div class="drawer-body">
        <!-- 样本数量 -->
        <div class="form-group" style="margin-bottom:18px;">
          <label class="form-label">测评样本数量</label>
          <div style="display:flex;align-items:center;gap:10px;">
            <input type="range" v-model.number="count" min="1" :max="maxCount" style="flex:1;" />
            <input class="form-input" type="number" v-model.number="count" :min="1" :max="maxCount" style="width:70px;text-align:center;" />
          </div>
          <div style="font-size:10.5px;color:var(--text-dim);margin-top:4px;">
            共 {{ totalSamples }} 条样本，{{ unevaluated }} 条未评测
          </div>
        </div>

        <!-- 维度选择 -->
        <div class="form-group" style="margin-bottom:18px;">
          <label class="form-label">测评维度（不选则全部测评）</label>
          <div class="dim-check-grid">
            <label v-for="d in dimOptions" :key="d.key" class="dim-check-item" :class="{ checked: selectedDims.includes(d.key) }">
              <input type="checkbox" :value="d.key" v-model="selectedDims" />
              <span>{{ d.label }}</span>
            </label>
          </div>
          <div style="margin-top:6px;display:flex;gap:8px;">
            <button class="btn btn-xs btn-ghost" @click="selectedDims = dimOptions.map(d => d.key)">全选</button>
            <button class="btn btn-xs btn-ghost" @click="selectedDims = []">清空</button>
          </div>
        </div>

        <!-- 进度 -->
        <div v-if="running" class="batch-progress" style="margin-bottom:14px;">
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;font-size:11px;">
            <span style="color:var(--text-secondary);">{{ statusText }}</span>
            <span style="color:var(--text-dim);font-family:var(--font-mono);">{{ done }} / {{ count }}</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill" :style="{ width: pct + '%' }"></div>
          </div>
        </div>

        <!-- 结果摘要 -->
        <div v-if="resultSummary" class="batch-result" style="padding:10px 12px;background:var(--bg-base);border-radius:var(--radius-sm);border:1px solid var(--border-subtle);">
          <div style="font-size:11px;font-weight:600;color:var(--text-dim);margin-bottom:6px;">测评结果</div>
          <div style="display:flex;gap:14px;font-size:12px;">
            <span style="color:var(--success);">成功 {{ resultSummary.success }}</span>
            <span v-if="resultSummary.fail" style="color:var(--danger);">失败 {{ resultSummary.fail }}</span>
          </div>
        </div>
      </div>
      <div class="drawer-footer">
        <button class="btn btn-outline btn-sm" @click="$emit('close')" :disabled="running">关闭</button>
        <button class="btn btn-primary btn-sm" @click="startBatch" :disabled="running || count <= 0">
          {{ running ? '测评中...' : '开始批量测评' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { DIM16_KEYS, DIM16_LABELS } from '../utils/dimension-config.js'
import * as mainDatasetApi from '../api/mainDataset.js'

const props = defineProps({
  visible: Boolean,
  totalSamples: { type: Number, default: 0 },
  unevaluated: { type: Number, default: 0 },
})

const emit = defineEmits(['close', 'done'])

const count = ref(10)
const selectedDims = ref([])
const running = ref(false)
const done = ref(0)
const resultSummary = ref(null)

const maxCount = computed(() => Math.max(1, props.unevaluated || props.totalSamples || 1))
const pct = computed(() => (count.value > 0 ? Math.round(done.value / count.value * 100) : 0))
const statusText = computed(() => running.value ? (done.value < count.value ? '正在测评...' : '测评完成') : '')

const dimOptions = DIM16_KEYS.map((k, i) => ({ key: 'D' + (i + 1), label: DIM16_LABELS[i] }))

async function startBatch() {
  if (running.value) return
  running.value = true
  done.value = 0
  resultSummary.value = null

  try {
    const result = await mainDatasetApi.batchEvaluate(count.value, selectedDims.value)
    done.value = result.total
    resultSummary.value = result
    emit('done', result)
  } catch (e) {
    resultSummary.value = { success: 0, fail: count.value }
  } finally {
    running.value = false
  }
}
</script>

<style scoped>
.form-group { display: flex; flex-direction: column; }
.dim-check-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; }
.dim-check-item {
  display: flex; align-items: center; gap: 4px; padding: 5px 7px;
  border-radius: 5px; border: 1px solid var(--border-subtle); font-size: 11px;
  color: var(--text-muted); cursor: pointer; transition: all var(--fast);
}
.dim-check-item:hover { border-color: var(--border-hover); }
.dim-check-item.checked { border-color: var(--accent); color: var(--text); background: var(--accent-soft); }
.dim-check-item input { accent-color: var(--accent); }
.progress-track { height: 6px; background: var(--bg-base); border-radius: 3px; overflow: hidden; border: 1px solid var(--border-subtle); }
.progress-fill { height: 100%; background: var(--accent); border-radius: 3px; transition: width .3s ease; }
</style>
