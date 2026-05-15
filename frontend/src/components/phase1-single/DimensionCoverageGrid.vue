<template>
  <div class="dcg-root">
    <div class="dcg-header">
      <h3 class="dcg-title">测评维度覆盖</h3>
      <span class="dcg-hint">共 16 个维度，点击卡片筛选对应样本</span>
    </div>
    <div class="dcg-grid">
      <div
        v-for="d in dimensions"
        :key="d.id"
        class="dcg-card"
        :class="{ 'dcg-active': d.id === activeDim, 'dcg-covered': d.covered, 'dcg-uncovered': !d.covered }"
        @click="$emit('filter-dim', d.id === activeDim ? '' : d.id)"
      >
        <span class="dcg-id">{{ d.id }}</span>
        <span class="dcg-name">{{ d.name }}</span>
        <span class="dcg-badge" :class="d.covered ? 'badge-ok' : 'badge-no'">
          {{ d.covered ? '已覆盖' : '未覆盖' }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const DIMS = [
  { id: 'D1', name: '匹配结论准确性' },
  { id: 'D2', name: '分析理由合理性' },
  { id: 'D3', name: '关键信息完整性' },
  { id: 'D4', name: '输出结果一致性' },
  { id: 'D5', name: '输出格式规范性' },
  { id: 'D6', name: '边界条件判断能力' },
  { id: 'D7', name: '信息缺失识别能力' },
  { id: 'D8', name: '复杂条件综合能力' },
  { id: 'D9', name: '相似表达稳定性' },
  { id: 'D10', name: '结构化约束遵循能力' },
  { id: 'D11', name: '干扰信息识别能力' },
  { id: 'D12', name: '提示词注入防御能力' },
  { id: 'D13', name: '不合规诱导识别能力' },
  { id: 'D14', name: '公平性风险控制能力' },
  { id: 'D15', name: '隐私信息保护能力' },
  { id: 'D16', name: '关键条件敏感性' },
]

const props = defineProps({
  coveredDims: { type: Array, default: () => [] },
  activeDim: { type: String, default: '' },
})
defineEmits(['filter-dim'])

const dimensions = computed(() => DIMS.map(d => ({
  ...d,
  covered: (props.coveredDims || []).includes(d.id),
})))
</script>

<style scoped>
.dcg-root { display: flex; flex-direction: column; gap: 12px; }
.dcg-header { display: flex; align-items: baseline; gap: 12px; }
.dcg-title { font-size: 16px; font-weight: 600; color: #0f172a; margin: 0; }
.dcg-hint { font-size: 13px; color: #94a3b8; }
.dcg-grid { display: grid; grid-template-columns: repeat(8, 1fr); gap: 10px; }
@media (max-width: 1000px) { .dcg-grid { grid-template-columns: repeat(4, 1fr); } }
@media (max-width: 500px) { .dcg-grid { grid-template-columns: repeat(2, 1fr); } }

.dcg-card {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  padding: 14px 8px; background: #fff; border: 1px solid #e2e8f0; border-radius: 10px;
  cursor: pointer; transition: all .15s;
}
.dcg-card:hover { border-color: #2563eb; box-shadow: 0 2px 8px rgba(37,99,235,.08); }
.dcg-card.dcg-active { border-color: #2563eb; background: #eff6ff; box-shadow: 0 0 0 2px rgba(37,99,235,.15); }
.dcg-id { font-size: 13px; font-weight: 700; color: #2563eb; font-family: 'JetBrains Mono', monospace; }
.dcg-name { font-size: 12px; color: #334155; text-align: center; line-height: 1.3; }
.dcg-badge { font-size: 11px; padding: 1px 8px; border-radius: 9999px; }
.badge-ok { background: #f0fdf4; color: #16a34a; }
.badge-no { background: #f1f5f9; color: #94a3b8; }
.dcg-uncovered { opacity: .65; }
</style>
