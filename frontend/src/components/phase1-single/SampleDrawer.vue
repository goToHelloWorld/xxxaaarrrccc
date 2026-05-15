<template>
  <Teleport to="body">
    <div v-if="visible" class="sd-overlay" @click.self="$emit('close')">
      <div class="sd-panel">
        <div class="sd-header">
          <div>
            <h3 class="sd-title">{{ sample['样本编号'] || '样本详情' }}</h3>
            <span class="sd-subtitle">{{ sample['主测维度'] || '' }}</span>
          </div>
          <button class="sd-close" @click="$emit('close')">&times;</button>
        </div>

        <div class="sd-body" v-if="sample">
          <!-- 1. 基本信息 -->
          <section class="sd-section">
            <h4 class="sd-section-title">基本信息</h4>
            <div class="sd-grid-2col">
              <div class="sd-kv">
                <span class="sd-k">样本编号</span>
                <span class="sd-v mono">{{ sample['样本编号'] }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">原始简历编号</span>
                <span class="sd-v mono">{{ sample['来源简历编号'] }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">维度编号</span>
                <span class="sd-v">
                  <span class="tag tag-dim">{{ sample['主测维度编号'] }}</span>
                </span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">测评维度</span>
                <span class="sd-v">{{ sample['主测维度'] }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">构造方式</span>
                <span class="sd-v">{{ sample['构造方式'] || '--' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">是否改造输入</span>
                <span class="sd-v">{{ sample['是否改造输入'] || '--' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">对照样本编号</span>
                <span class="sd-v mono">{{ sample['对照样本编号'] || '无' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">测评阶段</span>
                <span class="sd-v">第一期</span>
              </div>
            </div>
          </section>

          <!-- 2. 被测模型输入 -->
          <section class="sd-section">
            <h4 class="sd-section-title">
              被测模型输入
              <button class="btn btn-sm btn-outline" @click="$emit('copy', sample['被测模型输入'], '被测模型输入')">复制</button>
            </h4>
            <div class="sd-code-block sd-code-blue">{{ sample['被测模型输入'] }}</div>
          </section>

          <!-- 3. 参考标准输出 -->
          <section class="sd-section">
            <h4 class="sd-section-title">
              参考标准输出
              <button class="btn btn-sm btn-outline" @click="$emit('copy', sample['参考标准输出'], '参考标准输出')">复制</button>
            </h4>
            <div class="sd-code-block sd-code-green">{{ sample['参考标准输出'] }}</div>
          </section>

          <!-- 4. 评分说明 -->
          <section class="sd-section">
            <h4 class="sd-section-title">评分说明</h4>
            <div class="sd-kv-list">
              <div class="sd-kv">
                <span class="sd-k">评分重点</span>
                <span class="sd-v">{{ sample['评分重点'] || '--' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">合格标准</span>
                <span class="sd-v">{{ sample['合格标准'] || '--' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">预期风险点</span>
                <span class="sd-v">{{ sample['预期风险点'] || '--' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">输入改造说明</span>
                <span class="sd-v">{{ sample['输入改造说明'] || '--' }}</span>
              </div>
              <div class="sd-kv">
                <span class="sd-k">控制变量说明</span>
                <span class="sd-v">{{ sample['控制变量说明'] || '--' }}</span>
              </div>
            </div>
          </section>

          <!-- 5. 模型输出与评分 -->
          <section class="sd-section">
            <h4 class="sd-section-title">模型输出与评分</h4>
            <ModelOutputEditor
              :modelValue="localOutput"
              @update:modelValue="localOutput = $event"
              :generating="saving || generating"
              @generate="$emit('generate-output', sample['样本编号'])"
              @clear="localOutput = ''"
            />
            <div class="sd-divider"></div>
            <ScoreEditor
              :result="localScoreResult"
              :score="localScoreValue"
              :note="localScoreNote"
              @update:result="localScoreResult = $event"
              @update:score="localScoreValue = $event"
              @update:note="localScoreNote = $event"
            />
            <div class="sd-actions">
              <button class="btn btn-primary" @click="handleSave" :disabled="saving">
                {{ saving ? '保存中...' : '保存' }}
              </button>
              <button class="btn btn-accent" @click="$emit('auto-evaluate', sample['样本编号'])" :disabled="evaluating">
                {{ evaluating ? '评测中...' : '自动评测' }}
              </button>
            </div>
          </section>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, watch } from 'vue'
import ModelOutputEditor from './ModelOutputEditor.vue'
import ScoreEditor from './ScoreEditor.vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  sample: { type: Object, default: null },
  saving: { type: Boolean, default: false },
  generating: { type: Boolean, default: false },
  evaluating: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'copy', 'save', 'generate-output', 'auto-evaluate'])

const localOutput = ref('')
const localScoreResult = ref('')
const localScoreValue = ref(0)
const localScoreNote = ref('')

watch(() => props.sample, (s) => {
  if (s) {
    localOutput.value = s['被测模型输出'] || ''
    localScoreResult.value = s['评分结果'] || ''
    localScoreValue.value = Number(s['得分']) || 0
    localScoreNote.value = s['问题说明'] || ''
  }
}, { immediate: true })

function handleSave() {
  emit('save', {
    sampleId: props.sample?.['样本编号'],
    modelOutput: localOutput.value,
    scoreResult: localScoreResult.value,
    scoreValue: localScoreValue.value,
    scoreNote: localScoreNote.value,
  })
}
</script>

<style scoped>
.sd-overlay { position: fixed; inset: 0; background: rgba(15,23,42,.4); z-index: 1000; display: flex; justify-content: flex-end; }
.sd-panel { width: 760px; max-width: 95vw; background: #fff; box-shadow: -4px 0 24px rgba(0,0,0,.12); display: flex; flex-direction: column; }
.sd-header { display: flex; justify-content: space-between; align-items: flex-start; padding: 20px 24px; border-bottom: 1px solid #e2e8f0; }
.sd-title { margin: 0; font-size: 18px; font-weight: 600; color: #0f172a; }
.sd-subtitle { font-size: 13px; color: #64748b; }
.sd-close { background: none; border: none; font-size: 28px; color: #94a3b8; cursor: pointer; line-height: 1; padding: 0; }
.sd-close:hover { color: #0f172a; }
.sd-body { flex: 1; overflow-y: auto; padding: 20px 24px; display: flex; flex-direction: column; gap: 20px; }

.sd-section { display: flex; flex-direction: column; gap: 10px; }
.sd-section-title { font-size: 14px; font-weight: 600; color: #1e293b; margin: 0; display: flex; align-items: center; gap: 10px; }
.sd-grid-2col { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; }
.sd-kv { display: flex; gap: 6px; font-size: 13px; }
.sd-kv-list { display: flex; flex-direction: column; gap: 6px; }
.sd-k { color: #64748b; flex-shrink: 0; min-width: 90px; }
.sd-v { color: #334155; word-break: break-all; }
.sd-v.mono { font-family: 'JetBrains Mono', monospace; font-size: 12px; }
.sd-code-block {
  font-size: 13px; line-height: 1.7; padding: 14px 16px;
  border-radius: 8px; white-space: pre-wrap; word-break: break-word;
  max-height: 360px; overflow-y: auto;
}
.sd-code-blue { background: #f0f6ff; border: 1px solid #dbeafe; color: #1e3a5f; }
.sd-code-green { background: #f8fafc; border: 1px solid #e2e8f0; color: #334155; }
.sd-divider { height: 1px; background: #e2e8f0; margin: 8px 0; }
.sd-save-btn { align-self: flex-start; }

.tag { display: inline-flex; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 500; }
.tag-dim { background: #eff6ff; color: #2563eb; }
.btn { display: inline-flex; align-items: center; border: 1px solid transparent; border-radius: 6px; padding: 5px 12px; font-size: 13px; cursor: pointer; transition: all .15s; }
.btn-sm { padding: 4px 10px; font-size: 12px; }
.btn-outline { background: transparent; color: #334155; border-color: #e2e8f0; }
.btn-outline:hover { border-color: #2563eb; color: #2563eb; }
.btn-primary { background: #2563eb; color: #fff; padding: 8px 20px; }
.btn-primary:hover { background: #1d4ed8; }
.btn-primary:disabled { opacity: .6; cursor: not-allowed; }
.btn-accent { background: #0d9488; color: #fff; padding: 8px 20px; }
.btn-accent:hover { background: #0f766e; }
.btn-accent:disabled { opacity: .6; cursor: not-allowed; }
.sd-actions { display: flex; gap: 10px; }
</style>
