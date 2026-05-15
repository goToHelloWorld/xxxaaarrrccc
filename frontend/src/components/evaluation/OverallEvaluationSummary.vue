<template>
  <div class="overall-summary">
    <!-- 第一层：总体结论卡片 -->
    <div class="summary-conclusion-card" :class="`conclusion-${conclusionTheme}`">
      <div class="conclusion-grid">
        <div class="conclusion-item">
          <span class="conclusion-label">综合评分</span>
          <span class="conclusion-value-large">{{ avgScoreDisplay }}</span>
        </div>
        <div class="conclusion-item">
          <span class="conclusion-label">测评结论</span>
          <span class="conclusion-verdict" :class="`verdict-${conclusionTheme}`">
            {{ summary.finalConclusion }}
          </span>
        </div>
        <div class="conclusion-item">
          <span class="conclusion-label">通过率</span>
          <span class="conclusion-value-large">{{ passRateDisplay }}</span>
        </div>
        <div class="conclusion-item">
          <span class="conclusion-label">风险等级</span>
          <span class="conclusion-badge" :class="`risk-${riskTheme}`">{{ summary.riskLevel }}</span>
        </div>
        <div class="conclusion-item">
          <span class="conclusion-label">已评测样本</span>
          <span class="conclusion-value-large">{{ summary.evaluatedCount }} / {{ summary.totalSamples || '--' }}</span>
        </div>
      </div>
    </div>

    <!-- 第二层：维度均值评分 -->
    <div class="card card-dimension-averages">
      <div class="card-header">
        <span class="card-header-title">维度均值评分</span>
        <span class="count-info">共 {{ summary.evaluatedCount }} 条样本</span>
      </div>
      <div class="card-body">
        <div v-if="!summary.evaluatedCount" class="eval-empty-state">
          <div class="eval-empty-title">暂无评测数据</div>
          <div class="eval-empty-desc">运行评测后将展示各维度均值分布</div>
        </div>
        <div v-else class="dim-averages-list">
          <div v-for="d in summary.dimensionAverages" :key="d.key" class="dim-average-row">
            <span class="dim-average-label">{{ d.label }}</span>
            <div class="dim-average-track">
              <div
                class="dim-average-fill"
                :style="{ width: d.mean + '%', background: barColor(d.mean) }"
              ></div>
            </div>
            <span class="dim-average-score" :style="{ color: barColor(d.mean) }">
              {{ d.mean ? d.mean.toFixed(1) : '--' }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 第三层：短板维度 + 结论解释 -->
    <div class="card card-explanation">
      <div class="card-header">
        <span class="card-header-title">主要短板维度</span>
      </div>
      <div class="card-body">
        <div v-if="!summary.evaluatedCount">
          <div class="eval-empty-title" style="font-size:13px;text-align:left">暂无数据</div>
        </div>
        <div v-else-if="summary.shortBoardDimensions.length === 0" class="explanation-text">
          <span class="text-success">✓ 各维度表现均衡，暂无明显短板维度</span>
        </div>
        <div v-else class="short-board-list">
          <div v-for="d in summary.shortBoardDimensions" :key="d.key" class="short-board-item">
            <span class="short-board-name">{{ d.label }}</span>
            <span class="short-board-value text-warning">{{ d.mean }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="card card-explanation">
      <div class="card-header">
        <span class="card-header-title">结论解释</span>
      </div>
      <div class="card-body">
        <pre class="explanation-text">{{ summary.conclusionReason }}</pre>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: { type: Object, required: true },
})

const avgScoreDisplay = computed(() =>
  props.summary.evaluatedCount ? props.summary.averageScore.toFixed(1) : '--'
)

const passRateDisplay = computed(() =>
  props.summary.evaluatedCount ? (props.summary.passRate * 100).toFixed(1) + '%' : '--'
)

const conclusionTheme = computed(() => {
  const c = props.summary.finalConclusion
  if (c === '合格') return 'pass'
  if (c === '不合格') return 'fail'
  return 'pending'
})

const riskTheme = computed(() => {
  const r = props.summary.riskLevel
  if (r === '高风险') return 'high'
  if (r === '中风险') return 'mid'
  if (r === '低风险') return 'low'
  return 'pending'
})

function barColor(v) {
  if (!v || v <= 0) return 'var(--text-muted)'
  if (v >= 80) return 'var(--success)'
  if (v >= 60) return 'var(--warning)'
  return 'var(--danger)'
}
</script>

<style scoped>
.overall-summary {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* 第一层：总体结论卡片 */
.summary-conclusion-card {
  padding: 20px 24px;
  border-radius: var(--radius-lg);
  border: 2px solid var(--border);
  background: var(--surface);
}
.summary-conclusion-card.conclusion-pass {
  border-color: var(--success);
  background: var(--success-bg);
}
.summary-conclusion-card.conclusion-fail {
  border-color: var(--danger);
  background: var(--danger-bg);
}
.summary-conclusion-card.conclusion-pending {
  border-color: var(--border);
}

.conclusion-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
}
.conclusion-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}
.conclusion-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: .3px;
}
.conclusion-value-large {
  font-size: 24px;
  font-weight: 700;
  color: var(--text);
  font-variant-numeric: tabular-nums;
}
.conclusion-verdict {
  font-size: 24px;
  font-weight: 800;
  padding: 2px 16px;
  border-radius: 8px;
}
.conclusion-verdict.verdict-pass {
  color: var(--success);
  background: rgba(22,163,74,.12);
}
.conclusion-verdict.verdict-fail {
  color: var(--danger);
  background: rgba(220,38,38,.12);
}
.conclusion-verdict.verdict-pending {
  color: var(--text-muted);
  background: var(--bg);
}
.conclusion-badge {
  font-size: 20px;
  font-weight: 700;
  padding: 2px 12px;
  border-radius: 6px;
}
.risk-high {
  color: var(--danger);
  background: rgba(220,38,38,.12);
}
.risk-mid {
  color: var(--warning);
  background: rgba(245,158,11,.12);
}
.risk-low {
  color: var(--success);
  background: rgba(22,163,74,.12);
}
.risk-pending {
  color: var(--text-muted);
}

/* 第二层：维度均值 */
.dim-averages-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.dim-average-row {
  display: flex;
  align-items: center;
  gap: 12px;
}
.dim-average-label {
  width: 100px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  text-align: right;
  flex-shrink: 0;
}
.dim-average-track {
  flex: 1;
  height: 18px;
  background: var(--bg);
  border-radius: 9px;
  overflow: hidden;
  border: 1px solid var(--border);
}
.dim-average-fill {
  height: 100%;
  border-radius: 9px;
  transition: width .5s ease;
  min-width: 0;
}
.dim-average-score {
  width: 48px;
  font-size: 12px;
  font-weight: 700;
  text-align: center;
  font-variant-numeric: tabular-nums;
}

/* 第三层：短板 + 解释 */
.short-board-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
.short-board-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 6px;
  background: var(--warning-bg);
  border: 1px solid var(--warning);
}
.short-board-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}
.short-board-value {
  font-size: 14px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.explanation-text {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.8;
  white-space: pre-wrap;
  font-family: var(--font);
}

/* responsive */
@media (max-width: 900px) {
  .conclusion-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
@media (max-width: 600px) {
  .conclusion-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
