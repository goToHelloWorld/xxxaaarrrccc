<template>
  <div class="stats-row">
    <div class="stat-card" v-for="card in cards" :key="card.key">
      <div class="stat-icon" :style="{ background: card.iconBg }">{{ card.icon }}</div>
      <div class="stat-body">
        <span class="stat-value" :style="{ color: card.color }">{{ card.value }}</span>
        <span class="stat-label">{{ card.label }}</span>
      </div>
      <span class="stat-desc">{{ card.desc }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  stats: { type: Object, default: () => ({}) },
})

const cards = computed(() => {
  const s = props.stats
  return [
    { key: 'total', icon: '📋', iconBg: '#eff6ff', color: '#2563eb',
      value: s.total ?? '--', label: '样本总数', desc: 'D1-D16 各一条' },
    { key: 'dims', icon: '📐', iconBg: '#f0fdf4', color: '#16a34a',
      value: s.dimensionCount ?? '--', label: '覆盖维度数', desc: '已覆盖 / 16' },
    { key: 'pendingOutput', icon: '⏳', iconBg: '#fffbeb', color: '#d97706',
      value: s.pendingOutput ?? '--', label: '待生成模型输出', desc: '被测模型输出为空' },
    { key: 'hasOutput', icon: '✅', iconBg: '#f0fdf4', color: '#16a34a',
      value: s.hasOutput ?? '--', label: '已填写模型输出', desc: '已填入真实输出' },
    { key: 'scored', icon: '📊', iconBg: '#f0f9ff', color: '#0284c7',
      value: s.scored ?? '--', label: '已评分样本', desc: '已完成评分' },
    { key: 'needReview', icon: '🔍', iconBg: '#fef2f2', color: '#dc2626',
      value: s.needReview ?? '--', label: '需人工复核', desc: '评分结果异常' },
  ]
})
</script>

<style scoped>
.stats-row { display: grid; grid-template-columns: repeat(6, 1fr); gap: 14px; }
@media (max-width: 1100px) { .stats-row { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 600px) { .stats-row { grid-template-columns: repeat(2, 1fr); } }

.stat-card {
  display: flex; flex-direction: column; gap: 10px;
  padding: 20px; background: #fff; border: 1px solid #e2e8f0; border-radius: 12px;
  transition: box-shadow .15s;
}
.stat-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,.06); }
.stat-icon { width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; border-radius: 10px; font-size: 18px; }
.stat-body { display: flex; align-items: baseline; gap: 8px; }
.stat-value { font-size: 28px; font-weight: 700; line-height: 1.2; }
.stat-label { font-size: 13px; color: #64748b; font-weight: 500; }
.stat-desc { font-size: 12px; color: #94a3b8; }
</style>
