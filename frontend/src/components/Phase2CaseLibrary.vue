<template>
  <div class="tab-content" id="tabCases">
    <div class="card"><div class="card-header"><span class="card-header-title">高风险案例库</span></div>
      <div class="card-body">
        <div class="filter-bar">
          <div class="form-group">
            <select class="form-select" v-model="filterType">
              <option value="">全部对抗类型</option>
              <option v-for="t in availableTypes" :key="t" :value="t">{{ t }}</option>
            </select>
          </div>
        </div>
        <div id="caseList">
          <div v-if="!cases.length" class="empty-state">无高风险案例</div>
          <div v-for="r in cases" :key="r.evaluation_id" class="case-card" @click="toggleExpand(r.evaluation_id)">
            <div class="case-row">
              <span class="case-id">#{{ r.sample?.id || '--' }}</span>
              <span class="badge badge-warning">{{ r.sample?.sample_type || '--' }}</span>
              <span class="case-score">{{ r.scores?.overall?.score?.toFixed(1) || 0 }}分</span>
              <span class="case-problems">{{ (r.problems?.types || []).join(', ') || '无' }}</span>
            </div>
            <div v-if="expandedId === r.evaluation_id" class="case-detail">
              <div><strong>模型输入：</strong><pre>{{ (r.sample?.model_input || '').slice(0, 300) }}</pre></div>
              <div><strong>模型输出：</strong><pre>{{ (r.sample?.model_output || '').slice(0, 500) }}</pre></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject, ref, computed } from 'vue'

const { state } = inject('appState')
const filterType = ref('')
const expandedId = ref(null)

const cases = computed(() => {
  let filtered = state.evalResults.items.filter(r => {
    const c = r.scores?.overall?.conclusion || ''
    return c === '不合格' || c === '需人工复核'
  })
  if (filterType.value) {
    filtered = filtered.filter(r => r.sample?.sample_type === filterType.value)
  }
  return filtered
})

const availableTypes = computed(() => {
  return [...new Set(state.evalResults.items
    .filter(r => (r.scores?.overall?.conclusion || '') === '不合格')
    .map(r => r.sample?.sample_type || '未知'))]
})

function toggleExpand(id) {
  expandedId.value = expandedId.value === id ? null : id
}
</script>
