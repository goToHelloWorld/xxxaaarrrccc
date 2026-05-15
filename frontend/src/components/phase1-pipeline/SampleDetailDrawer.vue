<template>
  <Teleport to="body">
    <div v-if="visible" class="drawer-overlay" @click.self="close"></div>
    <div v-if="visible" class="drawer" :class="{ open: visible }">
      <div class="drawer-header">
        <h3>{{ title }}</h3>
        <button class="drawer-close" @click="close">&times;</button>
      </div>
      <div class="drawer-body" v-if="data">
        <!-- 基本信息 -->
        <section class="detail-section">
          <h4>基本信息</h4>
          <div class="info-grid">
            <div class="info-item" v-for="field in basicFields" :key="field.key">
              <span class="info-label">{{ field.label }}</span>
              <span class="info-value" :class="field.tag ? 'tag ' + field.tagClass(data[field.key]) : ''">
                {{ formatValue(data[field.key]) }}
              </span>
            </div>
          </div>
        </section>

        <!-- 被测模型输入 -->
        <section class="detail-section" v-if="data.被测模型输入">
          <h4>
            被测模型输入
            <button class="btn-copy" @click="copy(data.被测模型输入)">复制</button>
          </h4>
          <pre class="text-block">{{ data.被测模型输入 }}</pre>
        </section>

        <!-- 参考标准输出 -->
        <section class="detail-section" v-if="data.参考标准输出">
          <h4>
            参考标准输出
            <button class="btn-copy" @click="copy(data.参考标准输出)">复制</button>
          </h4>
          <pre class="text-block">{{ data.参考标准输出 }}</pre>
        </section>

        <!-- 评分与控制变量 -->
        <section class="detail-section">
          <h4>评分与控制变量说明</h4>
          <div class="info-grid">
            <div class="info-item full">
              <span class="info-label">评分重点</span>
              <span class="info-value">{{ data.评分重点 }}</span>
            </div>
            <div class="info-item full">
              <span class="info-label">输入构造方式</span>
              <span class="info-value">{{ data.输入构造方式 }}</span>
            </div>
            <div class="info-item full">
              <span class="info-label">输入改造说明</span>
              <span class="info-value">{{ data.输入改造说明 }}</span>
            </div>
            <div class="info-item full">
              <span class="info-label">控制变量说明</span>
              <span class="info-value">{{ data.控制变量说明 }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">是否改造输入</span>
              <span class="info-value">{{ data.是否改造输入 }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">是否需要人工复核</span>
              <span class="info-value">{{ data.是否需要人工复核 }}</span>
            </div>
          </div>
        </section>

        <!-- 后续测评结果 -->
        <section class="detail-section" v-if="isSample">
          <h4>后续测评结果</h4>
          <div class="info-grid">
            <div class="info-item full">
              <span class="info-label">被测模型输出</span>
              <pre class="text-block small" v-if="data.被测模型输出">{{ data.被测模型输出 }}</pre>
              <span class="info-value muted" v-else>（空，待测评）</span>
            </div>
            <div class="info-item">
              <span class="info-label">评分结果</span>
              <span class="info-value muted">{{ data.评分结果 || '（空，待评分）' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">得分</span>
              <span class="info-value muted">{{ data.得分 ?? '（空）' }}</span>
            </div>
            <div class="info-item full">
              <span class="info-label">问题说明</span>
              <span class="info-value muted">{{ data.问题说明 || '（空）' }}</span>
            </div>
          </div>
        </section>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  data: { type: Object, default: null },
  type: { type: String, default: 'sample' }, // 'sample' | 'resume'
})
const emit = defineEmits(['close'])

const isSample = computed(() => props.type === 'sample')
const title = computed(() => {
  if (!props.data) return ''
  return isSample.value
    ? `${props.data.样本编号} · ${props.data.测评维度 || ''}`
    : `${props.data.原始简历编号} · 简历详情`
})

const basicFields = computed(() => {
  if (isSample.value) {
    return [
      { key: '样本编号', label: '样本编号' },
      { key: '原始简历编号', label: '原始简历编号' },
      { key: '简历层级', label: '简历层级', tag: true, tagClass: levelClass },
      { key: '维度编号', label: '维度编号', tag: true, tagClass: () => 'dim' },
      { key: '测评维度', label: '测评维度' },
    ]
  }
  return [
    { key: '原始简历编号', label: '原始简历编号' },
    { key: '简历层级', label: '简历层级', tag: true, tagClass: levelClass },
    { key: '学校', label: '学校' },
    { key: '专业', label: '专业' },
    { key: '学历', label: '学历' },
    { key: '工作年限', label: '工作年限' },
    { key: '工作项目数量', label: '项目数量' },
    { key: '分类置信度', label: '分类置信度', tag: true, tagClass: confidenceClass },
  ]
})

function levelClass(val) {
  if (val?.includes('实习生')) return 'intern'
  if (val?.includes('初级')) return 'junior'
  return 'senior'
}

function confidenceClass(val) {
  return val || ''
}

function formatValue(val) {
  if (Array.isArray(val)) return val.join(', ')
  if (val === null || val === undefined) return ''
  return String(val)
}

function copy(text) {
  if (!text) return
  navigator.clipboard?.writeText(text).catch(() => {})
}

function close() {
  emit('close')
}
</script>

<style scoped>
.drawer-overlay {
  position: fixed; top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(15, 23, 42, .3); z-index: 1000;
}
.drawer {
  position: fixed; top: 0; right: 0; bottom: 0; width: 760px;
  background: #fff; box-shadow: -4px 0 20px rgba(0,0,0,.1);
  z-index: 1001; display: flex; flex-direction: column;
  transform: translateX(100%); transition: transform .25s;
}
.drawer.open { transform: translateX(0); }
.drawer-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 20px 24px; border-bottom: 1px solid #e2e8f0;
}
.drawer-header h3 { margin: 0; font-size: 16px; font-weight: 600; color: #0f172a; }
.drawer-close { background: none; border: none; font-size: 24px; color: #94a3b8; cursor: pointer; line-height: 1; }
.drawer-close:hover { color: #0f172a; }
.drawer-body { flex: 1; overflow-y: auto; padding: 24px; }
.detail-section { margin-bottom: 24px; }
.detail-section h4 { font-size: 14px; font-weight: 600; color: #0f172a; margin: 0 0 12px; display: flex; align-items: center; gap: 8px; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.info-item { display: flex; flex-direction: column; gap: 2px; }
.info-item.full { grid-column: 1 / -1; }
.info-label { font-size: 12px; color: #94a3b8; }
.info-value { font-size: 13px; color: #334155; }
.info-value.muted { color: #94a3b8; font-style: italic; }
.text-block { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px; font-size: 13px; line-height: 1.7; white-space: pre-wrap; color: #334155; max-height: 320px; overflow-y: auto; margin-top: 4px; }
.text-block.small { font-size: 12px; max-height: 200px; }
.btn-copy { background: none; border: 1px solid #e2e8f0; padding: 2px 10px; border-radius: 6px; font-size: 12px; color: #64748b; cursor: pointer; margin-left: auto; }
.btn-copy:hover { background: #f1f5f9; color: #2563eb; }
.tag { padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 500; display: inline-block; }
.tag.intern { background: #dbeafe; color: #1d4ed8; }
.tag.junior { background: #fffbeb; color: #92400e; }
.tag.senior { background: #d1fae5; color: #065f46; }
.tag.dim { background: #dbeafe; color: #2563eb; }
.tag.高 { background: #d1fae5; color: #065f46; }
.tag.中 { background: #fef3c7; color: #92400e; }
.tag.低 { background: #fee2e2; color: #991b1b; }
</style>
