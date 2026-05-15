<template>
  <div v-if="visible" class="drawer-overlay" @click.self="$emit('close')">
    <div class="drawer-panel" style="width: 420px;">
      <div class="drawer-header">
        <span class="drawer-title">配置被测模型 API</span>
        <button class="drawer-close" @click="$emit('close')">✕</button>
      </div>
      <div class="drawer-body">
        <div class="form-group">
          <label class="form-label">API 基础地址</label>
          <input class="form-input" v-model="apiBaseUrl" placeholder="http://xxx:port/v1" />
        </div>
        <div class="form-group">
          <label class="form-label">API Key</label>
          <input class="form-input" v-model="apiKey" type="password" placeholder="sk-... 或 Bearer xxx" />
        </div>
        <div class="form-group">
          <label class="form-label">模型名称</label>
          <input class="form-input" v-model="modelName" placeholder="qwen3.6-27b" />
        </div>
        <div class="form-hint">
          被测模型用于「生成输出」步骤。裁判模型保持服务端配置不变。
        </div>
      </div>
      <div class="drawer-footer">
        <button class="btn btn-outline" @click="$emit('close')">取消</button>
        <button class="btn btn-primary" @click="handleSave" :disabled="saving">
          {{ saving ? '保存中...' : '保存配置' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { getModelConfig, updateModelConfig } from '../api/modelConfig.js'

const props = defineProps({ visible: Boolean })
const emit = defineEmits(['close', 'saved'])

const apiBaseUrl = ref('')
const apiKey = ref('')
const modelName = ref('')
const saving = ref(false)

watch(() => props.visible, async (v) => {
  if (!v) return
  try {
    const cfg = await getModelConfig()
    apiBaseUrl.value = cfg.apiBaseUrl || ''
    apiKey.value = cfg.apiKey || ''
    modelName.value = cfg.modelName || ''
  } catch (e) { /* ignore */ }
})

async function handleSave() {
  saving.value = true
  try {
    await updateModelConfig({
      apiBaseUrl: apiBaseUrl.value.trim(),
      apiKey: apiKey.value.trim(),
      modelName: modelName.value.trim(),
    })
    emit('saved')
    emit('close')
  } catch (e) {
    alert('保存失败: ' + e.message)
  } finally {
    saving.value = false
  }
}
</script>
