<template>
  <div class="moe-root">
    <label class="moe-label">被测模型输出</label>
    <textarea
      class="moe-textarea"
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value)"
      placeholder="请粘贴或输入被测模型真实输出内容..."
      rows="10"
    ></textarea>
    <div class="moe-actions">
      <span class="moe-hint">{{ charCount }} 字</span>
      <button class="btn btn-sm btn-outline" @click="$emit('clear')">清空</button>
      <button class="btn btn-sm btn-ghost" @click="$emit('generate')" :disabled="generating">
        {{ generating ? '生成中...' : '自动生成' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
  generating: { type: Boolean, default: false },
})
defineEmits(['update:modelValue', 'clear', 'generate'])

const charCount = computed(() => (props.modelValue || '').length)
</script>

<style scoped>
.moe-root { display: flex; flex-direction: column; gap: 8px; }
.moe-label { font-size: 13px; font-weight: 600; color: #1e293b; }
.moe-textarea {
  width: 100%; min-height: 200px; padding: 12px 14px;
  font-size: 13px; line-height: 1.7; color: #334155;
  background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px;
  resize: vertical; font-family: inherit;
}
.moe-textarea:focus { outline: none; border-color: #2563eb; box-shadow: 0 0 0 3px rgba(37,99,235,.1); }
.moe-actions { display: flex; align-items: center; gap: 8px; }
.moe-hint { font-size: 12px; color: #94a3b8; margin-right: auto; }
.btn { display: inline-flex; align-items: center; border: 1px solid transparent; border-radius: 6px; padding: 5px 12px; font-size: 13px; cursor: pointer; transition: all .15s; }
.btn-sm { padding: 4px 10px; font-size: 12px; }
.btn-outline { background: transparent; color: #334155; border-color: #e2e8f0; }
.btn-outline:hover { border-color: #2563eb; color: #2563eb; }
.btn-ghost { background: transparent; color: #2563eb; }
.btn-ghost:hover { background: #eff6ff; }
.btn:disabled { opacity: .5; cursor: not-allowed; }
</style>
