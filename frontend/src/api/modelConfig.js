/** 被测模型 API 配置 */

async function request(url, options = {}) {
  const res = await fetch(url, options)
  const data = await res.json()
  if (data.code !== 200) throw new Error(data.message || '请求失败')
  return data.data
}

export function getModelConfig() {
  return request('/api/model-config')
}

export function updateModelConfig(config) {
  return request('/api/model-config', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config),
  })
}
