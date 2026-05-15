/** Phase1 单维度控制变量测评集 API */
const BASE = '/api/evaluation/phase1/single-dimension-dataset'

async function request(path, options = {}) {
  const url = path.startsWith('http') ? path : `${BASE}${path}`
  const res = await fetch(url, options)
  const json = await res.json()
  if (json.code !== 200) throw new Error(json.message || '请求失败')
  return json.data
}

export function importDataset(payload) {
  return request('/import', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function getDataset() {
  return request('')
}

export function getSample(sampleId) {
  return request(`/samples/${encodeURIComponent(sampleId)}`)
}

export function updateModelOutput(sampleId, modelOutput) {
  return request(`/samples/${encodeURIComponent(sampleId)}/model-output`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ modelOutput, mode: 'manual' }),
  })
}

export function generateModelOutput(sampleId) {
  return request(`/samples/${encodeURIComponent(sampleId)}/model-output`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode: 'generate' }),
  })
}

export function updateScore(sampleId, scoreData) {
  return request(`/samples/${encodeURIComponent(sampleId)}/score`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(scoreData),
  })
}

export function runEvaluation(sampleId) {
  return request(`/samples/${encodeURIComponent(sampleId)}/score`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode: 'evaluate' }),
  })
}

export function getExportUrl(type) {
  return `${BASE}/export?type=${type}`
}

export function downloadExport(type) {
  const url = getExportUrl(type)
  if (type === 'json') {
    window.open(url, '_blank')
  } else {
    const a = document.createElement('a')
    a.href = url
    a.download = `phase1_single_dim_dataset.${type}`
    a.click()
  }
}
