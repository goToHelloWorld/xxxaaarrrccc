/** 主页面数据集 API — 导入、样本浏览、生成、评测 */

async function request(url, options = {}) {
  const res = await fetch(url, options)
  const data = await res.json()
  if (data.code !== 200) throw new Error(data.message || '请求失败')
  return data.data
}

export function importDataset(file) {
  const formData = new FormData()
  formData.append('file', file)
  return fetch('/api/dataset/import', { method: 'POST', body: formData })
    .then(r => r.json())
    .then(data => {
      if (data.code !== 200) throw new Error(data.message || '导入失败')
      return data.data
    })
}

export function getCurrentDataset() {
  return request('/api/dataset/current')
}

export function getSamples(params = {}) {
  const qs = new URLSearchParams()
  if (params.page) qs.set('page', params.page)
  if (params.page_size) qs.set('page_size', params.page_size)
  if (params.dim) qs.set('dim', params.dim)
  if (params.keyword) qs.set('keyword', params.keyword)
  return request(`/api/dataset/samples?${qs}`)
}

export function generateOutput(sampleId) {
  return request(`/api/dataset/samples/${encodeURIComponent(sampleId)}/generate`, { method: 'POST' })
}

export function evaluateSample(sampleId) {
  return request(`/api/dataset/samples/${encodeURIComponent(sampleId)}/evaluate`, { method: 'POST' })
}

export function batchGenerate(sampleCount) {
  return request(`/api/dataset/samples/batch-generate?sample_count=${sampleCount}`, { method: 'POST' })
}

export function batchEvaluate(sampleCount, dimensions = '') {
  const dims = Array.isArray(dimensions) ? dimensions.join(',') : dimensions
  return request(`/api/dataset/samples/batch-evaluate?sample_count=${sampleCount}&dimensions=${encodeURIComponent(dims)}`, { method: 'POST' })
}

export function downloadExport(format) {
  window.open(`/api/dataset/export?format=${format}`, '_blank')
}
