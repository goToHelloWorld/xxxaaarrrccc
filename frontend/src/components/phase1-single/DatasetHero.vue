<template>
  <div class="hero-root">
    <div class="hero-text">
      <h1 class="hero-title">第一期单维度控制变量测评集</h1>
      <p class="hero-desc">
        基于一条原始基础简历，围绕 16 个测评维度构造 16 条单维度样本。
        每条样本只主测一个维度，只改变一个目标变量，用于验证被测模型在单项能力上的表现。
      </p>
      <div class="hero-meta" v-if="dataset">
        <span class="meta-tag"><span class="meta-icon">📋</span> {{ dataset.total || 0 }} 条样本</span>
        <span class="meta-tag"><span class="meta-icon">📐</span> {{ dataset.dimensionCount || 0 }} 个维度</span>
        <span class="meta-tag"><span class="meta-icon">📅</span> {{ dataset.importedAt || '未导入' }}</span>
      </div>
    </div>
    <div class="hero-actions">
      <button v-if="!dataset" class="btn btn-primary" @click="$emit('import')" :disabled="importing">
        <span v-if="importing" class="spinner"></span>
        {{ importing ? '导入中...' : '导入 Excel' }}
      </button>
      <template v-else>
        <button class="btn btn-outline" @click="$emit('export', 'xlsx')">导出 Excel</button>
        <button class="btn btn-outline" @click="$emit('export', 'json')">导出 JSON</button>
        <button class="btn btn-outline" @click="$emit('export', 'csv')">导出 CSV</button>
        <button class="btn btn-ghost" @click="$emit('import')" :disabled="importing">重新导入</button>
      </template>
    </div>
  </div>
</template>

<script setup>
defineProps({
  dataset: { type: Object, default: null },
  importing: { type: Boolean, default: false },
})
defineEmits(['import', 'export'])
</script>

<style scoped>
.hero-root {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 24px;
  padding: 28px 32px;
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 50%, #fff 100%);
  border: 1px solid #e2e8f0; border-radius: 14px;
}
.hero-text { flex: 1; }
.hero-title { font-size: 22px; font-weight: 700; color: #0f172a; margin: 0 0 10px; }
.hero-desc { font-size: 14px; line-height: 1.65; color: #475569; margin: 0 0 14px; max-width: 680px; }
.hero-meta { display: flex; gap: 12px; flex-wrap: wrap; }
.meta-tag { display: inline-flex; align-items: center; gap: 4px; font-size: 13px; color: #475569; background: rgba(255,255,255,.7); padding: 4px 12px; border-radius: 9999px; }
.meta-icon { font-size: 14px; }
.hero-actions { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; flex-shrink: 0; }

.btn { display: inline-flex; align-items: center; gap: 6px; border-radius: 8px; padding: 8px 16px; font-size: 14px; font-weight: 500; cursor: pointer; border: 1px solid transparent; transition: all .15s; white-space: nowrap; }
.btn-primary { background: #2563eb; color: #fff; }
.btn-primary:hover { background: #1d4ed8; }
.btn-primary:disabled { opacity: .6; cursor: not-allowed; }
.btn-outline { background: #fff; color: #334155; border-color: #d1d5db; }
.btn-outline:hover { border-color: #2563eb; color: #2563eb; }
.btn-ghost { background: transparent; color: #2563eb; }
.btn-ghost:hover { background: #eff6ff; }
.spinner { width: 14px; height: 14px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; animation: spin .6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
