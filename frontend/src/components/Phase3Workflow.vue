<template>
  <div class="tab-content active" id="tabWorkflow">
    <div class="card"><div class="card-header"><span class="card-header-title">批量评测进度</span></div>
      <div class="card-body">
        <div class="progress-bar-wrap"><div class="progress-bar-fill" :style="{ width: progress.pct + '%' }"></div></div>
        <div class="progress-text">{{ progress.label }}</div>
      </div>
    </div>
    <div class="btn-group">
      <button class="btn btn-primary" @click="startBatch" :disabled="state.batchState.running">开始批量评测</button>
      <button class="btn btn-outline" @click="state.batchState.running ? pauseBatch() : resumeBatch()" :disabled="!state.batchState.running && !state.batchState.paused">
        {{ state.batchState.paused ? '继续' : '暂停' }}
      </button>
    </div>
    <div class="detail-table-wrap-inner" style="margin-top:16px;">
      <table v-if="recentResults.length" class="detail-table">
        <thead><tr><th>样本ID</th><th>结论</th><th>风险</th><th>综合得分</th></tr></thead>
        <tbody>
          <tr v-for="r in recentResults" :key="r.evaluation_id || r.sample?.id">
            <td>{{ r.sample?.id || '-' }}</td>
            <td>{{ r.scores?.overall?.conclusion || '-' }}</td>
            <td>{{ r.scores?.overall?.risk_level || '-' }}</td>
            <td>{{ r.scores?.overall?.score != null ? r.scores.overall.score.toFixed(1) : '-' }}</td>
          </tr>
        </tbody>
      </table>
      <p v-else class="empty-state" style="padding:20px;">暂无评测结果</p>
    </div>
  </div>
</template>

<script setup>
import { inject, computed } from 'vue'

const { state, runBatchEvalNext, pauseBatch, resumeBatch } = inject('appState')

const progress = computed(() => {
  const bs = state.batchState
  if (!bs.total) return { pct: 0, current: 0, total: 0, label: '就绪' }
  return {
    pct: Math.round(bs.current / bs.total * 100),
    current: bs.current,
    total: bs.total,
    label: bs.paused ? '已暂停' : bs.running ? `评测中 ${bs.current}/${bs.total}` : '就绪',
  }
})

const recentResults = computed(() => {
  return state.evalResults.items.slice(0, 50)
})

function startBatch() {
  runBatchEvalNext(state.samples.total || 100)
}
</script>
