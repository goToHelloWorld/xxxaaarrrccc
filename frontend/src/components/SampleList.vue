<template>
  <div class="card">
    <div class="card-header">
      <span class="card-header-title">样本列表</span>
      <span class="card-header-meta">{{ state.importedSamples.total || 0 }} 条</span>
    </div>
    <div class="card-body" style="padding:8px 12px;">
      <div class="filter-bar">
        <select class="form-select" v-model="state.importedFilters.dim" @change="handleFilterChange" style="flex:1;">
          <option value="">全部维度</option>
          <option v-for="d in dimOptions" :key="d.value" :value="d.value">{{ d.label }}</option>
        </select>
        <input class="form-input" v-model="state.importedFilters.keyword" placeholder="搜索样本编号/维度/输入..." @input="debouncedKeyword" style="flex:2;" />
      </div>
      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>样本编号</th>
              <th>维度</th>
              <th>层级</th>
              <th>被测模型输入</th>
              <th>输出状态</th>
              <th>评分</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in state.importedSamples.items" :key="s['样本编号']"
                class="sample-row"
                :class="{ selected: isSelected(s) }"
                @click="onRowClick(s)">
              <td class="col-id">{{ s['样本编号'] || '-' }}</td>
              <td>{{ s['维度编号'] || '-' }} {{ s['测试维度'] ? s['测试维度'].slice(0,6) : '' }}</td>
              <td>{{ s['简历层级'] || '-' }}</td>
              <td><span class="cell-truncate" :title="s['被测模型输入']">{{ truncate(s['被测模型输入'], 40) }}</span></td>
              <td>
                <span class="badge" :class="s['被测模型输出'] && s['被测模型输出'].trim() ? 'badge-ok' : 'badge-muted'">
                  {{ s['被测模型输出'] && s['被测模型输出'].trim() ? '已生成' : '未生成' }}
                </span>
              </td>
              <td>
                <span v-if="s['评分结果']" class="badge" :class="scoreBadgeClass(s)">
                  {{ s['得分'] || s['评分结果'] }}
                </span>
                <span v-else class="badge badge-muted">-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="state.importedSamples.totalPages > 1" class="pagination">
        <button :disabled="state.importedSamples.page <= 1" @click="goPage(state.importedSamples.page - 1)">← 上一页</button>
        <span class="page-info">{{ state.importedSamples.page }} / {{ state.importedSamples.totalPages }}</span>
        <button :disabled="state.importedSamples.page >= state.importedSamples.totalPages" @click="goPage(state.importedSamples.page + 1)">下一页 →</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { inject } from 'vue'
import { DIM16_KEYS, DIM16_LABELS } from '../utils/dimension-config.js'

const { state, loadImportedSamples, debounce } = inject('appState')

const emit = defineEmits(['select-sample'])

const dimOptions = DIM16_KEYS.map((k, i) => ({
  value: 'D' + (i + 1),
  label: `D${i + 1} ${DIM16_LABELS[i]}`,
}))

function handleFilterChange() {
  loadImportedSamples(1)
}

const debouncedKeyword = debounce(() => {
  loadImportedSamples(1)
}, 300)

function goPage(page) {
  if (page < 1 || page > state.importedSamples.totalPages) return
  loadImportedSamples(page)
}

function onRowClick(sample) {
  emit('select-sample', sample)
}

function isSelected(sample) {
  return state.selectedSample && state.selectedSample['样本编号'] === sample['样本编号']
}

function scoreBadgeClass(s) {
  const val = parseFloat(s['得分'])
  if (isNaN(val)) return s['评分结果'] === '合格' ? 'badge-ok' : 'badge-warn'
  return val >= 80 ? 'badge-ok' : val >= 60 ? 'badge-warn' : 'badge-fail'
}

function truncate(str, max) {
  if (!str) return ''
  return str.length > max ? str.slice(0, max) + '...' : str
}
</script>
