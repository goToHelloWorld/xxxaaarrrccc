/**
 * 人岗匹配第一期测评数据集处理系统 — API 客户端
 * Base URL: /api/phase1-pipeline
 */

const BASE = '/api/phase1-pipeline'

async function request(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  const json = await res.json()
  if (json.code !== 200) {
    throw new Error(json.message || '请求失败')
  }
  return json.data
}

// ── 导入原始数据 ──────────────────────────
export async function importFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  const res = await fetch(`${BASE}/import`, { method: 'POST', body: formData })
  const json = await res.json()
  if (json.code !== 200) throw new Error(json.message || '导入失败')
  return json.data
}

// ── 解析原始数据 ──────────────────────────
export async function parseResumes(datasetId) {
  return request(`${BASE}/${datasetId}/parse`, { method: 'POST' })
}

// ── 简历层级分类 ──────────────────────────
export async function classifyResumes(datasetId) {
  return request(`${BASE}/${datasetId}/classify`, { method: 'POST' })
}

// ── 抽取基础简历池 ────────────────────────
export async function selectPool(datasetId, countPerLevel = 10) {
  return request(`${BASE}/${datasetId}/select?count_per_level=${countPerLevel}`, { method: 'POST' })
}

// ── 生成 480 条测评样本 ────────────────────
export async function generateSamples(datasetId) {
  return request(`${BASE}/${datasetId}/generate`, { method: 'POST' })
}

// ── 获取流水线状态 ────────────────────────
export async function getPipelineStatus(datasetId) {
  return request(`${BASE}/${datasetId}`)
}

// ── 分页查询样本 ──────────────────────────
export async function listSamples(datasetId, params = {}) {
  const qs = new URLSearchParams()
  if (params.page) qs.set('page', params.page)
  if (params.page_size) qs.set('page_size', params.page_size)
  if (params.dim) qs.set('dim', params.dim)
  if (params.level) qs.set('level', params.level)
  if (params.keyword) qs.set('keyword', params.keyword)
  const q = qs.toString()
  return request(`${BASE}/${datasetId}/samples${q ? '?' + q : ''}`)
}

// ── 单条样本详情 ──────────────────────────
export async function getSample(datasetId, sampleId) {
  return request(`${BASE}/${datasetId}/samples/${sampleId}`)
}

// ── 更新模型输出 ──────────────────────────
export async function updateModelOutput(datasetId, sampleId, body) {
  return request(`${BASE}/${datasetId}/samples/${sampleId}/model-output`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

// ── 更新评分 ─────────────────────────────
export async function updateScore(datasetId, sampleId, body) {
  return request(`${BASE}/${datasetId}/samples/${sampleId}/score`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

// ── 导出 ─────────────────────────────────
export function getExportUrl(datasetId, format = 'xlsx') {
  return `${BASE}/${datasetId}/export?format=${format}`
}

export async function downloadExport(datasetId, format = 'xlsx') {
  const url = getExportUrl(datasetId, format)
  const res = await fetch(url)
  if (!res.ok) throw new Error('导出失败')
  const blob = await res.blob()
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `phase1_dataset_${datasetId}.${format === 'xlsx' ? 'xlsx' : format}`
  a.click()
  URL.revokeObjectURL(a.href)
}

// ── 列出所有数据集 ────────────────────────
export async function listDatasets() {
  return request(`${BASE}/datasets`)
}
