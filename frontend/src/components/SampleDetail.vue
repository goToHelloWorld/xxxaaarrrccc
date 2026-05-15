<template>
  <div v-if="state.selectedSample" class="card">
    <div class="card-header">
      <span class="card-header-title">样本详情</span>
      <span class="card-header-meta">{{ state.selectedSample['样本编号'] }}</span>
    </div>
    <div class="card-body">
      <div class="sample-meta-row">
        <span class="sample-meta-tag">维度：{{ state.selectedSample['维度编号'] }} {{ state.selectedSample['测试维度'] }}</span>
        <span class="sample-meta-tag">层级：{{ state.selectedSample['简历层级'] || '-' }}</span>
        <span class="sample-meta-tag">阶段：{{ state.selectedSample['测评阶段'] || '-' }}</span>
      </div>
      <div class="sample-field">
        <label class="form-label">被测模型输入</label>
        <textarea class="form-textarea" rows="6" readonly
                  :value="state.selectedSample['被测模型输入'] || ''"></textarea>
      </div>
      <div class="sample-field">
        <label class="form-label">参考标准输出</label>
        <textarea class="form-textarea" rows="5" readonly
                  :value="state.selectedSample['参考标准输出'] || ''"></textarea>
      </div>
      <div class="sample-field">
        <label class="form-label">被测模型输出</label>
        <textarea class="form-textarea" rows="6" readonly
                  :value="state.selectedSample['被测模型输出'] || ''"></textarea>
      </div>
      <div v-if="state.selectedSample['评分结果']" class="sample-score-bar">
        <span class="badge" :class="scoreTagClass()">
          {{ state.selectedSample['评分结果'] }} · {{ state.selectedSample['得分'] }}分
        </span>
        <span v-if="state.selectedSample['问题说明']" style="font-size:11.5px;color:var(--text-muted);">
          {{ state.selectedSample['问题说明'] }}
        </span>
      </div>
      <div class="sample-actions">
        <button class="btn btn-outline btn-sm" @click="$emit('generate')">生成输出</button>
        <button class="btn btn-primary btn-sm"
                :disabled="!state.selectedSample['被测模型输出']"
                @click="$emit('evaluate')">运行评测</button>
      </div>

      <!-- 单样本维度得分 -->
      <div v-if="sampleDimScores" class="dim-scores">
        <div class="dim-scores-title">维度评测得分</div>
        <div class="dim-scores-grid">
          <div v-for="d in sampleDimScores" :key="d.key" class="dim-item" :class="dimScoreClass(d)">
            <span class="dim-item-label">{{ d.label }}</span>
            <span class="dim-item-value">{{ d.score != null ? d.score : '—' }}</span>
            <span class="dim-item-status">{{ d.status }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div v-else class="card">
    <div class="card-header"><span class="card-header-title">样本详情</span></div>
    <div class="card-body">
      <div class="eval-empty">
        <div class="eval-empty-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" opacity="0.25"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="12" y2="16"/></svg>
        </div>
        <div class="eval-empty-title">请选择样本</div>
        <div class="eval-empty-desc">点击左侧样本列表中的样本查看详情</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { inject } from 'vue'
import { DIM16_KEYS, DIM16_LABELS, DIM16_THRESHOLDS, dimStatus } from '../utils/dimension-config.js'

const { state } = inject('appState')
defineEmits(['generate', 'evaluate'])

const sampleDimScores = computed(() => {
  if (!state.selectedSample) return null
  const sampleId = state.selectedSample['样本编号']
  const result = state.importedEvalResults?.find(
    r => r.sampleId === sampleId
  )
  if (!result) return null
  const ds = result.dimension_scores || result.scores?.sixteen_dimensions || {}
  const items = DIM16_KEYS.map((k, i) => {
    const v = ds[k]?.score ?? ds[k]
    const threshold = DIM16_THRESHOLDS[k] || 75
    return {
      key: k, label: DIM16_LABELS[i],
      score: v != null ? (typeof v === 'number' ? Math.round(v * 10) / 10 : v) : null,
      status: v != null ? dimStatus(v, threshold) : '无数据',
    }
  })
  return items.some(d => d.score != null) ? items : null
})

function dimScoreClass(d) {
  if (d.status === '达标') return 'dim-ok'
  if (d.status === '需关注') return 'dim-warn'
  if (d.status === '不达标') return 'dim-fail'
  return ''
}

function scoreTagClass() {
  const result = state.selectedSample['评分结果'] || ''
  if (result.includes('不合格')) return 'badge-fail'
  if (result.includes('合格')) return 'badge-ok'
  return 'badge-warn'
}
</script>
