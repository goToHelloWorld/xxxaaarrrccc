<template>
  <div class="st-root">
    <div class="st-toolbar">
      <div class="st-filters">
        <input
          class="st-search"
          type="text"
          :value="keyword"
          @input="$emit('update:keyword', $event.target.value)"
          placeholder="搜索样本编号或维度..."
        />
        <select class="st-select" :value="statusFilter" @change="$emit('update:statusFilter', $event.target.value)">
          <option value="">全部状态</option>
          <option value="pending">待填写输出</option>
          <option value="hasOutput">已有输出</option>
          <option value="scored">已评分</option>
          <option value="notScored">未评分</option>
        </select>
      </div>
      <div class="st-summary">
        <span class="st-count">{{ filteredSamples.length }} / {{ samples.length }} 条</span>
      </div>
    </div>

    <div class="st-table-wrap">
      <table class="st-table">
        <thead>
          <tr>
            <th style="width:100px">样本编号</th>
            <th style="width:85px">维度编号</th>
            <th style="width:18%">被测模型输入</th>
            <th style="width:16%">参考标准输出</th>
            <th style="width:90px">构造方式</th>
            <th style="width:90px">模型输出</th>
            <th style="width:85px">评分结果</th>
            <th style="width:130px">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="filteredSamples.length === 0">
            <td colspan="8" class="st-empty">暂无数据</td>
          </tr>
          <tr v-for="s in filteredSamples" :key="s['样本编号']">
            <td class="td-mono">{{ s['样本编号'] }}</td>
            <td>
              <span class="tag" :class="dimTagClass(s['主测维度编号'])">{{ s['主测维度编号'] }}</span>
              <div class="td-dim-name">{{ s['主测维度'] }}</div>
            </td>
            <td class="td-ellipsis" :title="s['被测模型输入']">
              {{ truncate(s['被测模型输入'], 80) }}
              <button class="link-btn" @click="$emit('copy', s['被测模型输入'], '被测模型输入')">复制</button>
            </td>
            <td class="td-ellipsis" :title="s['参考标准输出']">
              {{ truncate(s['参考标准输出'], 60) }}
              <button class="link-btn" @click="$emit('copy', s['参考标准输出'], '参考标准输出')">复制</button>
            </td>
            <td>
              <span class="tag tag-construct">{{ s['构造方式'] || '--' }}</span>
            </td>
            <td>
              <span v-if="s['被测模型输出']" class="tag tag-has-output">有</span>
              <span v-else class="tag tag-no-output">待填写</span>
            </td>
            <td>
              <span v-if="s['评分结果']" class="tag" :class="scoreTagClass(s['评分结果'])">{{ s['评分结果'] }}</span>
              <span v-else class="tag tag-no-output">未评分</span>
            </td>
            <td>
              <div class="td-actions">
                <button class="link-btn" @click="$emit('view-detail', s)">详情</button>
                <button class="link-btn" @click="$emit('copy', s['被测模型输入'], '被测模型输入')">复制输入</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  samples: { type: Array, default: () => [] },
  keyword: { type: String, default: '' },
  statusFilter: { type: String, default: '' },
})
defineEmits(['update:keyword', 'update:statusFilter', 'view-detail', 'copy'])

const filteredSamples = computed(() => {
  let list = props.samples
  const kw = (props.keyword || '').trim().toLowerCase()
  if (kw) {
    list = list.filter(s =>
      (s['样本编号'] || '').toLowerCase().includes(kw) ||
      (s['主测维度'] || '').toLowerCase().includes(kw) ||
      (s['主测维度编号'] || '').toLowerCase().includes(kw)
    )
  }
  const sf = props.statusFilter
  if (sf === 'pending') list = list.filter(s => !s['被测模型输出'] || !String(s['被测模型输出']).trim())
  if (sf === 'hasOutput') list = list.filter(s => s['被测模型输出'] && String(s['被测模型输出']).trim())
  if (sf === 'scored') list = list.filter(s => s['评分结果'] && String(s['评分结果']).trim())
  if (sf === 'notScored') list = list.filter(s => !s['评分结果'] || !String(s['评分结果']).trim())
  return list
})

function truncate(text, max) {
  if (!text) return ''
  return text.length > max ? text.slice(0, max) + '…' : text
}

function dimTagClass(dimId) {
  const isRisk = ['D12', 'D13', 'D14', 'D15'].includes(dimId)
  if (isRisk) return 'tag-risk'
  return 'tag-dim'
}

function scoreTagClass(result) {
  if (result === '合格') return 'tag-pass'
  if (result === '不合格') return 'tag-fail'
  if (result === '需复核') return 'tag-review'
  return 'tag-warn'
}
</script>

<style scoped>
.st-root { display: flex; flex-direction: column; gap: 12px; }
.st-toolbar { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.st-filters { display: flex; gap: 8px; }
.st-search {
  width: 220px; padding: 6px 12px; font-size: 13px;
  border: 1px solid #e2e8f0; border-radius: 8px; color: #334155;
}
.st-search:focus { outline: none; border-color: #2563eb; }
.st-select { padding: 6px 10px; font-size: 13px; border: 1px solid #e2e8f0; border-radius: 8px; color: #334155; background: #fff; }
.st-summary { font-size: 13px; color: #64748b; }
.st-count { font-weight: 600; color: #0f172a; }
.st-table-wrap { overflow-x: auto; border: 1px solid #e2e8f0; border-radius: 10px; }
.st-table { width: 100%; border-collapse: collapse; font-size: 13px; background: #fff; }
.st-table thead { background: #f8fafc; }
.st-table th {
  padding: 10px 12px; text-align: left; font-weight: 600; color: #1e293b;
  font-size: 12px; border-bottom: 1px solid #e2e8f0; white-space: nowrap;
}
.st-table td { padding: 8px 12px; border-bottom: 1px solid #f1f5f9; color: #334155; vertical-align: top; }
.st-table tbody tr:hover { background: #f8fafc; }
.td-mono { font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 500; }
.td-ellipsis { max-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.td-dim-name { font-size: 11px; color: #94a3b8; margin-top: 2px; }
.td-actions { display: flex; gap: 6px; flex-wrap: wrap; }
.st-empty { text-align: center; padding: 40px 16px; color: #94a3b8; font-size: 14px; }

.tag { display: inline-flex; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 500; white-space: nowrap; }
.tag-dim { background: #eff6ff; color: #2563eb; }
.tag-risk { background: #fef2f2; color: #dc2626; }
.tag-construct { background: #f1f5f9; color: #64748b; font-size: 10px; }
.tag-has-output { background: #f0fdf4; color: #16a34a; }
.tag-no-output { background: #f1f5f9; color: #94a3b8; }
.tag-pass { background: #f0fdf4; color: #16a34a; }
.tag-fail { background: #fef2f2; color: #dc2626; }
.tag-review { background: #f0f9ff; color: #0284c7; }
.tag-warn { background: #fffbeb; color: #d97706; }

.link-btn {
  background: none; border: none; color: #2563eb; font-size: 12px;
  cursor: pointer; padding: 0; white-space: nowrap;
}
.link-btn:hover { text-decoration: underline; }
</style>
