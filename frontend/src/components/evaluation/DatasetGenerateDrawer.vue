<template>
  <div v-if="visible" class="drawer-overlay" @click.self="close">
    <div class="drawer-panel">
      <div class="drawer-header">
        <span class="drawer-title">生成标准测评数据集</span>
        <button class="btn-close" @click="close">&times;</button>
      </div>

      <div class="drawer-body">
        <!-- 配置区 -->
        <div class="config-section">
          <h4 class="config-title">抽样配置</h4>
          <div class="config-grid">
            <div class="form-group">
              <label class="form-label">目标样本总数</label>
              <input class="form-input" type="number" min="10" max="500" v-model.number="config.targetCount" />
            </div>
            <div class="form-group">
              <label class="form-label">每维度最少样本数</label>
              <input class="form-input" type="number" min="1" max="50" v-model.number="config.minPerDimension" />
            </div>
            <div class="form-group">
              <label class="form-label">每源样本最多出现次数</label>
              <input class="form-input" type="number" min="1" max="5" v-model.number="config.maxSamplesPerSource" />
            </div>
          </div>

          <div class="config-checks">
            <label class="check-label">
              <input type="checkbox" v-model="config.includeAugmentedSamples" /> 包含增强样本
            </label>
            <label class="check-label">
              <input type="checkbox" v-model="config.includeRiskSamples" /> 包含高风险对抗样本
            </label>
            <label class="check-label">
              <input type="checkbox" v-model="config.allowRelaxSourceLimit" /> 允许放宽来源限制
            </label>
          </div>

          <div class="form-group" style="margin-top:12px;">
            <label class="form-label">启用的样本类型（留空=全部）</label>
            <div class="tag-select">
              <span v-for="t in sampleTypes" :key="t" class="tag-chip"
                    :class="{ active: !config.enabledSampleTypes.length || config.enabledSampleTypes.includes(t) }"
                    @click="toggleSampleType(t)">{{ t }}</span>
            </div>
          </div>

          <div class="form-group" style="margin-top:8px;">
            <label class="form-label">启用的风险能力（留空=全部）</label>
            <div class="tag-select">
              <span v-for="r in riskAbilities" :key="r" class="tag-chip"
                    :class="{ active: !config.enabledRiskAbilities.length || config.enabledRiskAbilities.includes(r) }"
                    @click="toggleRiskAbility(r)">{{ r }}</span>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="drawer-actions">
          <button class="btn btn-primary" :disabled="generating" @click="generate">
            <span v-if="generating" class="spinner-sm"></span>
            {{ generating ? '生成中...' : '生成预览' }}
          </button>
          <button class="btn btn-outline" :disabled="!result" @click="saveDataset">保存数据集</button>
          <button class="btn btn-outline" :disabled="!result" @click="exportDataset">导出JSON</button>
        </div>

        <!-- 结果统计 -->
        <div v-if="result" class="result-section">
          <h4 class="config-title">生成结果</h4>
          <div class="result-stats">
            <div class="stat-card">
              <div class="stat-value">{{ result.total }}</div>
              <div class="stat-label">样本总数</div>
            </div>
            <div class="stat-card">
              <div class="stat-value">{{ result.uniqueSourceCount }}</div>
              <div class="stat-label">独立来源</div>
            </div>
            <div class="stat-card">
              <div class="stat-value">{{ result.augmentedCount }}</div>
              <div class="stat-label">增强样本</div>
            </div>
            <div class="stat-card">
              <div class="stat-value">{{ result.highRiskCount }}</div>
              <div class="stat-label">高风险样本</div>
            </div>
            <div class="stat-card" :class="{ valid: result.isValid, invalid: !result.isValid }">
              <div class="stat-value">{{ result.isValid ? '✓' : '!' }}</div>
              <div class="stat-label">{{ result.isValid ? '校验通过' : '校验告警' }}</div>
            </div>
          </div>

          <!-- 维度分布 -->
          <div class="dist-section">
            <h5>维度分布</h5>
            <div class="dist-bars">
              <div v-for="(v, k) in result.dimensionDistribution" :key="k" class="dist-bar-item">
                <span class="dist-bar-label">{{ dimLabel(k) }}</span>
                <div class="dist-bar-track"><div class="dist-bar-fill" :style="{ width: barPct(v) }"></div></div>
                <span class="dist-bar-val">{{ v }}</span>
              </div>
            </div>
          </div>

          <!-- 校验消息 -->
          <div v-if="result.validationMessages?.length" class="validation-msgs">
            <div v-for="msg in result.validationMessages" :key="msg" class="validation-msg warn">⚠ {{ msg }}</div>
          </div>

          <!-- 样本预览表 -->
          <div class="preview-table-wrap" v-if="result.samples?.length">
            <h5>样本预览（前20条）</h5>
            <table class="matrix-table">
              <thead>
                <tr><th>#</th><th>样本ID</th><th>类型</th><th>主测维度</th><th>风险能力</th><th>是否增强</th></tr>
              </thead>
              <tbody>
                <tr v-for="(s, i) in result.samples.slice(0, 20)" :key="s.eval_sample_id">
                  <td>{{ i + 1 }}</td>
                  <td>{{ s.eval_sample_id }}</td>
                  <td>{{ s.sample_type }}</td>
                  <td>{{ s.primary_dimension }}</td>
                  <td>{{ s.risk_ability || '—' }}</td>
                  <td>{{ s.is_augmented ? '是' : '否' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-if="!result && !generating" class="empty-hint">
          配置抽样参数后点击"生成预览"，系统将从 {{ candidateCount }} 条候选样本中分层抽样
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, inject, onMounted } from 'vue'
import { DIM_KEYS, DIM_LABELS } from '../../utils/dimension-config.js'
import { SAMPLE_TYPES, RISK_ABILITIES } from '../../utils/sampleTypeConfigs.js'
import { generateDataset } from '../../utils/datasetSampler.js'

const { state, api, showToast } = inject('appState')

const props = defineProps({
  visible: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'saved'])

const sampleTypes = SAMPLE_TYPES
const riskAbilities = RISK_ABILITIES
const candidateCount = ref(28651)
const generating = ref(false)
const result = ref(null)

const config = reactive({
  targetCount: 120,
  minPerDimension: 10,
  maxSamplesPerSource: 2,
  includeAugmentedSamples: true,
  includeRiskSamples: true,
  allowRelaxSourceLimit: true,
  enabledSampleTypes: [],
  enabledRiskAbilities: [],
})

function dimLabel(k) {
  const i = DIM_KEYS.indexOf(k)
  return i >= 0 ? DIM_LABELS[i] : k
}

function barPct(v) {
  const max = Math.max(...Object.values(result.value?.dimensionDistribution || {}), 1)
  return Math.round(v / max * 100) + '%'
}

function toggleSampleType(t) {
  if (!config.enabledSampleTypes.length) {
    config.enabledSampleTypes = [...sampleTypes]
  }
  const idx = config.enabledSampleTypes.indexOf(t)
  if (idx >= 0) config.enabledSampleTypes.splice(idx, 1)
  else config.enabledSampleTypes.push(t)
}

function toggleRiskAbility(r) {
  if (!config.enabledRiskAbilities.length) {
    config.enabledRiskAbilities = [...riskAbilities]
  }
  const idx = config.enabledRiskAbilities.indexOf(r)
  if (idx >= 0) config.enabledRiskAbilities.splice(idx, 1)
  else config.enabledRiskAbilities.push(r)
}

async function generate() {
  generating.value = true
  result.value = null
  try {
    // Try backend first
    const res = await api('/evaluation/dataset/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        targetCount: config.targetCount,
        minPerDimension: config.minPerDimension,
        maxSamplesPerSource: config.maxSamplesPerSource,
        includeAugmentedSamples: config.includeAugmentedSamples,
        includeRiskSamples: config.includeRiskSamples,
        allowMaxSamplesPerSourceRelaxTo3: config.allowRelaxSourceLimit,
        enabledSampleTypes: config.enabledSampleTypes.length ? config.enabledSampleTypes : undefined,
        enabledRiskAbilities: config.enabledRiskAbilities.length ? config.enabledRiskAbilities : undefined,
      }),
    })
    const json = await res.json()
    if (json.code === 200 && json.data) {
      result.value = json.data
    } else {
      throw new Error(json.message || '生成失败')
    }
  } catch (e) {
    // Fallback: generate locally
    try {
      const samplesRes = await api('/evaluation/candidate-samples?limit=3000')
      const samplesJson = await samplesRes.json()
      const candidates = samplesJson.data?.samples || samplesJson.data || []
      candidateCount.value = samplesJson.data?.total || candidates.length
      if (candidates.length) {
        result.value = generateDataset(candidates, {
          targetCount: config.targetCount,
          minPerDimension: config.minPerDimension,
          maxSamplesPerSource: config.maxSamplesPerSource,
          includeAugmentedSamples: config.includeAugmentedSamples,
          includeRiskSamples: config.includeRiskSamples,
          allowMaxSamplesPerSourceRelaxTo3: config.allowRelaxSourceLimit,
          enabledSampleTypes: config.enabledSampleTypes.length ? config.enabledSampleTypes : undefined,
          enabledRiskAbilities: config.enabledRiskAbilities.length ? config.enabledRiskAbilities : undefined,
        })
      } else {
        showToast('无候选样本可用', 'warning')
      }
    } catch (e2) {
      showToast('生成失败: ' + (e2.message || '未知错误'), 'error')
    }
  } finally {
    generating.value = false
  }
}

async function saveDataset() {
  if (!result.value) return
  try {
    const res = await api('/evaluation/dataset/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(result.value),
    })
    const json = await res.json()
    if (json.code === 200) {
      showToast('数据集已保存', 'success')
      emit('saved', result.value)
    } else {
      showToast(json.message || '保存失败', 'error')
    }
  } catch (e) {
    showToast('保存失败', 'error')
  }
}

function exportDataset() {
  if (!result.value) return
  const blob = new Blob([JSON.stringify(result.value, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url; a.download = `${result.value.datasetId || 'dataset'}.json`
  document.body.appendChild(a); a.click(); document.body.removeChild(a); URL.revokeObjectURL(url)
}

function close() { emit('close') }
</script>

<style scoped>
.drawer-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,.4); z-index: 1000; display: flex; justify-content: flex-end; }
.drawer-panel { background: var(--surface); width: 680px; max-width: 95vw; height: 100%; overflow-y: auto; box-shadow: -4px 0 20px rgba(0,0,0,.1); display: flex; flex-direction: column; }
.drawer-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid var(--border); position: sticky; top: 0; background: var(--surface); z-index: 1; }
.drawer-title { font-size: 16px; font-weight: 700; }
.btn-close { background: none; border: none; font-size: 22px; cursor: pointer; color: var(--text-muted); }
.drawer-body { padding: 20px; flex: 1; overflow-y: auto; }
.config-title { font-size: 14px; font-weight: 600; margin-bottom: 12px; }
.config-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 12px; }
.config-checks { display: flex; gap: 20px; flex-wrap: wrap; }
.check-label { display: flex; align-items: center; gap: 6px; font-size: 13px; cursor: pointer; }
.tag-select { display: flex; flex-wrap: wrap; gap: 6px; }
.tag-chip { padding: 3px 10px; border-radius: 14px; font-size: 11px; border: 1px solid var(--border); cursor: pointer; color: var(--text-muted); transition: all .15s; }
.tag-chip.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.drawer-actions { display: flex; gap: 10px; margin: 16px 0; }
.spinner-sm { display: inline-block; width: 14px; height: 14px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; vertical-align: middle; margin-right: 4px; }
@keyframes spin { to { transform: rotate(360deg); } }

.result-stats { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-bottom: 16px; }
.stat-card { background: var(--bg); border-radius: 8px; padding: 12px; text-align: center; }
.stat-card.valid { border: 1px solid var(--success); }
.stat-card.invalid { border: 1px solid var(--danger); }
.stat-value { font-size: 22px; font-weight: 700; }
.stat-label { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

.dist-section { margin-bottom: 16px; }
.dist-section h5 { font-size: 12px; font-weight: 600; margin-bottom: 8px; color: var(--text-secondary); }
.dist-bars { display: flex; flex-direction: column; gap: 4px; }
.dist-bar-item { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.dist-bar-label { width: 70px; text-align: right; flex-shrink: 0; color: var(--text-muted); }
.dist-bar-track { flex: 1; height: 14px; background: var(--bg); border-radius: 7px; overflow: hidden; }
.dist-bar-fill { height: 100%; background: var(--accent); border-radius: 7px; transition: width .3s; min-width: 2px; }
.dist-bar-val { width: 30px; text-align: right; font-weight: 600; flex-shrink: 0; }

.validation-msgs { margin-bottom: 12px; }
.validation-msg { padding: 6px 10px; border-radius: 6px; font-size: 12px; margin-bottom: 4px; }
.validation-msg.warn { background: rgba(245,158,11,.1); color: #d97706; }

.preview-table-wrap { margin-top: 16px; }
.preview-table-wrap h5 { font-size: 12px; font-weight: 600; margin-bottom: 8px; }
.matrix-table { width: 100%; border-collapse: collapse; font-size: 11px; }
.matrix-table th, .matrix-table td { padding: 6px 8px; border: 1px solid var(--border); text-align: left; white-space: nowrap; }
.matrix-table th { background: var(--bg); font-weight: 600; color: var(--text-secondary); }

.empty-hint { text-align: center; padding: 40px 20px; color: var(--text-muted); font-size: 13px; line-height: 1.6; }
</style>
