<template>
  <header class="header">
    <div class="header-inner">
      <div class="header-left">
        <img :src="logoPath" class="header-logo" alt="雄安人才集团" />
        <div class="header-dot" :class="state.serviceOnline ? 'online' : 'offline'"></div>
        <span class="header-title">人岗匹配模型评测系统</span>
      </div>
      <div class="header-right">
        <div class="header-stat">
          <div class="header-dot" :class="state.serviceOnline ? 'online' : 'offline'" style="width:6px;height:6px;"></div>
          {{ state.serviceOnline ? '服务正常' : '服务离线' }}
        </div>
        <div class="header-stat">
          <svg class="header-stat-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2"/><line x1="9" y1="9" x2="15" y2="9"/><line x1="9" y1="13" x2="15" y2="13"/><line x1="9" y1="17" x2="12" y2="17"/></svg>
          {{ state.modelName }}
        </div>
        <div class="header-stat">
          <svg class="header-stat-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
          {{ sampleCountText }}
        </div>
        <div class="header-stat">
          <svg class="header-stat-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg>
          {{ phaseLabel }}
        </div>
<button class="header-btn header-btn-ghost" title="切换深色/浅色模式" @click="$emit('toggle-theme')">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
        </button>
      </div>
    </div>
  </header>
</template>

<script setup>
import { inject, computed, onMounted } from 'vue'
const { state, checkHealth } = inject('appState')
const logoPath = '/static/logo.png'

const sampleCountText = computed(() => {
  if (state.importedDataset?.total) {
    return (state.importedDataset.total).toLocaleString() + ' 条'
  }
  return state.datasets?.[state.currentPhase]?.sample_count?.toLocaleString() || '--'
})

const phaseLabel = computed(() => {
  if (state.importedDataset) return '导入数据集'
  return state.currentPhase === 'phase1' ? '第一阶段' : state.currentPhase === 'phase2' ? '第二阶段' : '第三阶段'
})

onMounted(() => {
  if (!state.serviceOnline) checkHealth()
})
</script>
