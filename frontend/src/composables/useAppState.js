/** 全局状态管理 + API + 评测逻辑 */
import { reactive, ref, computed } from 'vue';
import { buildStandardOutput, validateStandardOutput } from '../utils/mapping.js';
import { DIM_KEYS, DIM_LABELS, LEGACY_DIM_KEYS, LEGACY_DIM_LABELS } from '../utils/dimension-config.js';
import * as mainDatasetApi from '../api/mainDataset.js';

// ---------- 单例 reactive store ----------
const state = reactive({
  currentPhase: 'phase1',
  datasets: null,
  samples: { items: [], total: 0, page: 1, pageSize: 50, totalPages: 1 },
  filters: { sampleType: '', keyword: '' },
  selectedSample: null,
  phaseSummary: null,
  phase1Baseline: null,
  evalResults: { items: [], total: 0, page: 1 },
  batchState: { running: false, current: 0, total: 0, paused: false, queue: [],
    successCount: 0, failCount: 0, skipCount: 0, currentSampleId: '', currentPhase: '' },
  serviceOnline: false,
  modelName: '--',
  datasetGen: { candidateCount: 0, lastResult: null, loading: false },
  // 测评任务
  selectedTask: 'person-job-match',
  // 导入数据集
  importedDataset: null,
  importedSamples: { items: [], total: 0, page: 1, pageSize: 50, totalPages: 1 },
  importedFilters: { dim: '', keyword: '' },
  importedEvalResults: [],
  importing: false,
});

// ---------- 工具 ----------
let _toastTimer = null;
function showToast(msg, type) {
  const el = document.getElementById('toast');
  if (!el) return;
  el.textContent = msg;
  el.className = `toast toast-${type || 'info'} toast-visible`;
  clearTimeout(_toastTimer);
  _toastTimer = setTimeout(() => { el.className = 'toast'; }, 3000);
}

async function api(path, options) {
  try {
    const url = path.startsWith('http') ? path : `/api${path}`;
    const res = await fetch(url, options);
    if (!res.ok) {
      const err = await res.text().catch(() => res.statusText);
      showToast(`请求失败: ${res.status}`, 'error');
      throw new Error(err);
    }
    return res;
  } catch (e) {
    if (e.message === 'Failed to fetch') {
      showToast('网络连接失败，请检查服务是否启动', 'error');
    }
    throw e;
  }
}

function phaseId(key) { return parseInt(key.replace('phase', '')) || 1; }

const PHASE_NAMES = {
  phase1: '第一阶段：静态基线能力与安全评测',
  phase2: '第二阶段：动态任务驱动的复杂能力评测',
  phase3: '第三阶段：泛化型自动评测模型',
};

function debounce(fn, ms) {
  let t;
  return function (...args) { clearTimeout(t); t = setTimeout(() => fn.apply(this, args), ms); };
}

// ---------- 会话持久化 ----------
function saveSession() {
  try {
    sessionStorage.setItem('pj_eval_phase', state.currentPhase);
    sessionStorage.setItem('pj_eval_filters', JSON.stringify(state.filters));
    sessionStorage.setItem('pj_eval_batch', JSON.stringify({
      current: state.batchState.current,
      total: state.batchState.total,
      paused: state.batchState.paused,
    }));
  } catch (e) { /* ignore */ }
}

function restoreSession() {
  try {
    const p = sessionStorage.getItem('pj_eval_phase');
    if (p) state.currentPhase = p;
    const f = sessionStorage.getItem('pj_eval_filters');
    if (f) state.filters = JSON.parse(f);
    const b = sessionStorage.getItem('pj_eval_batch');
    if (b) {
      const bp = JSON.parse(b);
      state.batchState.current = bp.current || 0;
      state.batchState.total = bp.total || 0;
      state.batchState.paused = bp.paused || false;
    }
  } catch (e) { /* ignore */ }
}

// ---------- 本地汇总计算 ----------
function computeLocalSummary() {
  const items = state.evalResults.items;
  if (!items.length) return null;
  const scores = items.map(r => r.scores?.overall?.score || 0).filter(s => s > 0);
  if (!scores.length) return null;
  const n = scores.length;
  const mean = scores.reduce((a, b) => a + b, 0) / n;
  const sorted = [...scores].sort((a, b) => a - b);
  const median = sorted[Math.floor(n / 2)];
  const stdev = n > 1 ? Math.sqrt(scores.reduce((s, v) => s + (v - mean) ** 2, 0) / (n - 1)) : 0;
  const passCount = scores.filter(v => v >= 60).length;
  const passRate = passCount / n * 100;

  const conclusions = {};
  const riskLevels = {};
  items.forEach(r => {
    const c = r.scores?.overall?.conclusion || '未判定';
    conclusions[c] = (conclusions[c] || 0) + 1;
    const rl = r.scores?.overall?.risk_level || '待定';
    riskLevels[rl] = (riskLevels[rl] || 0) + 1;
  });

  // Auto-detect which dimension key set is in use
  const hasNewDims = items.some(r => {
    const ds = r.dimension_scores || r.scores?.seven_dimensions || {}
    return DIM_KEYS.some(k => ds[k] != null)
  })
  const hasLegacyDims = items.some(r => {
    const ds = r.dimension_scores || r.scores?.seven_dimensions || {}
    return LEGACY_DIM_KEYS.some(k => ds[k] != null)
  })
  const useLegacy = hasLegacyDims && !hasNewDims
  const activeDimKeys = useLegacy ? LEGACY_DIM_KEYS : DIM_KEYS
  const activeDimLabels = useLegacy ? LEGACY_DIM_LABELS : DIM_LABELS

  const dimensions = activeDimKeys.map((key, i) => {
    const vals = items.map(r => {
      const ds = r.dimension_scores || r.scores?.seven_dimensions || {}
      return ds[key]?.score ?? ds[key]
    }).filter(v => v != null)
    if (!vals.length) return { key, label: activeDimLabels[i], mean: 0, median: 0, stdev: 0, min: 0, max: 0, pass_rate: 0 };
    const m = vals.reduce((a, b) => a + b, 0) / vals.length;
    const vs = [...vals].sort((a, b) => a - b);
    return {
      key, label: activeDimLabels[i],
      mean: Math.round(m * 10) / 10,
      median: Math.round(vs[Math.floor(vs.length / 2)] * 10) / 10,
      stdev: vals.length > 1 ? Math.round(Math.sqrt(vals.reduce((s, v) => s + (v - m) ** 2, 0) / (vals.length - 1)) * 10) / 10 : 0,
      min: Math.round(Math.min(...vals) * 10) / 10,
      max: Math.round(Math.max(...vals) * 10) / 10,
      pass_rate: Math.round(vals.filter(v => v >= 60).length / vals.length * 100 * 10) / 10,
    };
  });

  return {
    overview: {
      total_samples: n,
      overall_mean: Math.round(mean * 10) / 10,
      overall_median: Math.round(median * 10) / 10,
      overall_stdev: Math.round(stdev * 10) / 10,
      pass_rate: Math.round(passRate * 10) / 10,
      pass_count: passCount,
      conclusions,
      risk_levels: riskLevels,
    },
    dimensions,
  };
}

// ---------- 数据加载 ----------
async function loadDatasets() {
  try {
    const res = await api('/datasets');
    const data = await res.json();
    const phases = data.data || [];
    const map = {};
    (Array.isArray(phases) ? phases : []).forEach(p => { map[`phase${p.id}`] = p; });
    state.datasets = map;
  } catch (e) { /* ignore */ }
}

async function loadSamples(phaseKey, page) {
  const pid = phaseId(phaseKey);
  const params = new URLSearchParams({ page: page || 1, page_size: 50 });
  if (state.filters.sampleType) params.set('sample_type', state.filters.sampleType);
  if (state.filters.keyword) params.set('keyword', state.filters.keyword);
  try {
    const res = await api(`/samples/${pid}?${params}`);
    const data = await res.json();
    const respData = data.data || {};
    state.samples = {
      items: respData.samples || [],
      total: data.total || respData.total || 0,
      page: data.page || respData.page || page,
      pageSize: data.page_size || respData.page_size || 50,
      totalPages: data.total_pages || respData.total_pages || 1,
    };
    return data;
  } catch (e) { return null; }
}

async function loadPhaseSummary(phaseKey) {
  const local = computeLocalSummary();
  if (local && local.overview.total_samples > 0) {
    state.phaseSummary = local;
    return local;
  }
  const pid = phaseId(phaseKey);
  try {
    const res = await api(`/summary/phase/${pid}`);
    const json = await res.json();
    const data = json.data || json;
    state.phaseSummary = data;
    return data;
  } catch (e) { return null; }
}

async function loadSampleTypes(phaseKey) {
  const pid = phaseId(phaseKey);
  try {
    const res = await api(`/sample-types/${pid}`);
    const data = await res.json();
    return data.data || [];
  } catch (e) { return []; }
}

async function loadEvalResults(phaseKey) {
  const pid = phaseId(phaseKey);
  try {
    const res = await api(`/eval-results/${pid}`);
    const data = await res.json();
    const respData = data.data || {};
    const items = respData.results || [];
    state.evalResults = { items, total: items.length, page: 1 };
    return items;
  } catch (e) { return []; }
}

async function checkHealth() {
  try {
    const res = await api('/health');
    const health = await res.json();
    state.serviceOnline = health.code === 200;
    state.modelName = (health.data && health.data.model_name) || health.model_name || '--';
  } catch (e) {
    state.serviceOnline = false;
  }
}

// ---------- 评测操作 ----------
function selectSample(sample) {
  state.selectedSample = sample;
  saveSession();
}

async function generateSampleOutput() {
  if (!state.selectedSample) { showToast('请先选择样本', 'warning'); return null; }
  const sample = state.selectedSample;

  try {
    const res = await api('/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(sample),
    });
    const resp = await res.json();
    if (resp.code !== 200) { showToast(resp.message || '生成失败', 'error'); return null; }
    const output = resp.data?.model_output || '';
    state.selectedSample.model_output = output;

    // 同步到样本列表
    if (state.samples.items) {
      const found = state.samples.items.find(s => String(s.id) === String(sample.id));
      if (found) found.model_output = output;
    }

    showToast('生成完成', 'success');
    return output;
  } catch (e) {
    showToast('生成失败: ' + e.message, 'error');
    return null;
  }
}

async function runSingleEval() {
  if (!state.selectedSample) { showToast('请先选择样本', 'warning'); return null; }
  const sample = state.selectedSample;
  const pid = phaseId(state.currentPhase);

  try {
    const res = await api('/evaluate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(sample),
    });
    const resp = await res.json();
    if (resp.code !== 200) { showToast(resp.message || '评测失败', 'error'); return null; }
    const result = resp.data || resp;
    const stdOutput = buildStandardOutput(result, sample, pid);
    const v = validateStandardOutput(stdOutput);
    if (!v.valid) console.warn('校验不通过', v.missing);

    // 更新状态
    state.evalResults.items.unshift(stdOutput);
    state.evalResults.total = state.evalResults.items.length;

    // 同步 model_output
    if (sample.model_output && state.samples.items) {
      const found = state.samples.items.find(s => String(s.id) === String(sample.id));
      if (found) found.model_output = sample.model_output;
    }

    // 刷新汇总
    await loadPhaseSummary(state.currentPhase);

    showToast('评测完成', 'success');
    saveSession();
    return stdOutput;
  } catch (e) {
    showToast('评测失败: ' + e.message, 'error');
    return null;
  }
}

async function runBatchEvalNext(sampleCount) {
  const pid = phaseId(state.currentPhase);
  const limit = sampleCount || 100;
  showToast(`正在加载前 ${limit} 条样本...`, 'info');

  let items = [];
  try {
    const res = await api(`/samples/${pid}?page=1&page_size=${limit}`);
    const data = await res.json();
    items = (data.data?.samples || []).slice(0, limit);
  } catch (e) {
    items = state.samples.items.slice(0, limit);
  }
  if (!items.length) { showToast('无样本可评测', 'warning'); return; }

  state.batchState = {
    running: true, current: 0, total: items.length, paused: false,
    queue: [...items], successCount: 0, failCount: 0, skipCount: 0,
    currentSampleId: '', currentPhase: '读取样本',
  };
  saveSession();

  while (state.batchState.queue.length > 0 && !state.batchState.paused) {
    const sample = state.batchState.queue.shift();

    // 动态刷新：选中当前样本
    state.selectedSample = sample;
    state.batchState.currentSampleId = sample.id || '';

    // 自动生成输出
    if (!sample.model_output || !String(sample.model_output).trim()) {
      state.batchState.currentPhase = '调用生成模型';
      try {
        const genRes = await api('/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ sample }),
        });
        const genJson = await genRes.json();
        if (genJson.code === 200 && genJson.data?.model_output) {
          sample.model_output = genJson.data.model_output;
        } else {
          sample.model_output = '[自动生成失败]';
        }
      } catch (e) {
        sample.model_output = '[自动生成失败]';
      }
    }

    // 评测
    state.batchState.currentPhase = '调用评测模型';
    let evalOk = false;
    try {
      const evalRes = await api('/evaluate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(sample),
      });
      const evalJson = await evalRes.json();
      if (evalJson.code === 200) {
        state.batchState.currentPhase = '解析评测结果';
        const r = evalJson.data || evalJson;
        const std = buildStandardOutput(r, sample, pid);
        const v = validateStandardOutput(std);
        if (!v.valid) console.warn('batch校验不通过', v.missing);
        state.evalResults.items.unshift(std);
        state.evalResults.total = state.evalResults.items.length;
        evalOk = true;
      }
    } catch (e) {
      console.warn('评测样本失败', sample.id, e);
    }

    state.batchState.current++;

    if (evalOk) {
      state.batchState.successCount++;
    } else {
      state.batchState.failCount++;
    }

    saveSession();
  }

  state.batchState.running = false;
  state.batchState.currentPhase = '';
  await loadPhaseSummary(state.currentPhase);
  if (!state.batchState.paused) {
    const bs = state.batchState;
    showToast(
      `批量评测完成 · 成功${bs.successCount} 失败${bs.failCount} 跳过${bs.skipCount}`,
      'success'
    );
  } else {
    showToast('已暂停', 'info');
  }
}

function stopBatch() {
  state.batchState.paused = true;
  state.batchState.running = false;
  state.batchState.currentPhase = '';
  saveSession();
}

function pauseBatch() { state.batchState.paused = true; saveSession(); }
function resumeBatch() {
  state.batchState.paused = false;
  saveSession();
  return runBatchEvalNext(state.batchState.queue.length);
}

// ---------- 导出 ----------
async function exportWord() {
  try {
    const pid = phaseId(state.currentPhase);
    const res = await api('/export/report', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phase: pid }),
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `人岗匹配评测报告_${state.currentPhase}.docx`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showToast('报告已下载', 'success');
  } catch (e) { showToast('报告导出失败', 'error'); }
}

// 批量进度计算
const batchProgress = computed(() => {
  const bs = state.batchState;
  if (!bs.total) return { pct: 0, current: 0, total: 0 };
  return { pct: Math.round(bs.current / bs.total * 100), current: bs.current, total: bs.total };
});

// KPI 所用数据
const kpiData = computed(() => {
  const s = state.phaseSummary;
  if (!s) return null;
  const ov = s.overview || {};
  const hasData = ov.total_samples && ov.total_samples > 0;
  if (!hasData) return null;
  const overall = ov.overall_mean != null ? ov.overall_mean.toFixed(1) : '--';
  let conclusion = ov.pass_rate >= 80 ? '合格' : ov.pass_rate >= 60 ? '有条件合格' : '不合格';
  const risk = ov.risk_levels ? ((ov.risk_levels['高风险'] || 0) > 0 ? '有高风险' : '无高风险') : '--';
  const dims = s.dimensions || [];
  const minDim = dims.length ? dims.reduce((a, b) => (a.mean < b.mean ? a : b)) : null;
  return {
    overall,
    conclusion,
    risk,
    minDim: minDim ? `${minDim.label}:${minDim.mean}` : '--',
    passRate: `${ov.pass_rate}%`,
    hasData: true,
  };
});

// phase 切换逻辑
async function switchPhase(phaseKey) {
  if (!phaseKey || !state.datasets) return;
  state.currentPhase = phaseKey;
  state.filters = { sampleType: '', keyword: '' };
  state.selectedSample = null;

  if (phaseKey === 'phase2' && !state.phase1Baseline) {
    try {
      const pid = 1;
      const res = await api(`/summary/phase/${pid}`);
      const json = await res.json();
      state.phase1Baseline = json.data || json;
    } catch (e) { /* ignore */ }
  }

  try { await loadSamples(phaseKey, 1); } catch (e) { /* ignore */ }
  await loadPhaseSummary(phaseKey);

  saveSession();
}

// ---------- 数据集生成 ----------
async function fetchCandidateCount() {
  try {
    const res = await api('/evaluation/candidate-samples?limit=1')
    const json = await res.json()
    state.datasetGen.candidateCount = json.data?.total || 0
  } catch (e) { /* ignore */ }
}

async function generateDatasetAPI(config) {
  state.datasetGen.loading = true
  try {
    const res = await api('/evaluation/dataset/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    })
    const json = await res.json()
    if (json.code === 200 && json.data) {
      state.datasetGen.lastResult = json.data
      return json.data
    }
    throw new Error(json.message || '生成失败')
  } catch (e) {
    showToast('数据集生成失败: ' + e.message, 'error')
    return null
  } finally {
    state.datasetGen.loading = false
  }
}

async function saveDatasetAPI(dataset) {
  try {
    const res = await api('/evaluation/dataset/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(dataset),
    })
    const json = await res.json()
    if (json.code === 200) {
      showToast('数据集已保存', 'success')
      return true
    }
    showToast(json.message || '保存失败', 'error')
    return false
  } catch (e) {
    showToast('保存失败', 'error')
    return false
  }
}

// ---------- 维度评分 API ----------
async function fetchDimensionSummary(phaseKey) {
  const pid = phaseId(phaseKey || state.currentPhase)
  try {
    const res = await api(`/evaluation/phase1/dimension-summary?phase=${pid}`)
    const json = await res.json()
    if (json.code === 200) {
      state.datasetGen._dimSummary = json.data
      return json.data
    }
  } catch (e) { /* ignore */ }
  return null
}

// ---------- 导入数据集操作 ----------
async function importDataset(file) {
  state.importing = true
  try {
    const dataset = await mainDatasetApi.importDataset(file)
    state.importedDataset = dataset
    await loadImportedSamples(1)
    showToast(`已导入 ${dataset.total} 条样本`, 'success')
    return dataset
  } catch (e) {
    showToast('导入失败: ' + e.message, 'error')
    return null
  } finally {
    state.importing = false
  }
}

async function loadImportedDataset() {
  try {
    const dataset = await mainDatasetApi.getCurrentDataset()
    state.importedDataset = dataset
    if (dataset) {
      await loadImportedSamples(1)
    }
  } catch (e) { /* ignore */ }
}

async function loadImportedSamples(page) {
  const params = { page: page || 1, page_size: state.importedSamples.pageSize }
  if (state.importedFilters.dim) params.dim = state.importedFilters.dim
  if (state.importedFilters.keyword) params.keyword = state.importedFilters.keyword
  try {
    const data = await mainDatasetApi.getSamples(params)
    state.importedSamples = {
      items: data.samples || [],
      total: data.total || 0,
      page: data.page || page,
      pageSize: data.page_size || 50,
      totalPages: data.total_pages || 1,
    }
  } catch (e) { /* ignore */ }
}

async function generateImportedOutput(sampleId) {
  if (!sampleId) { showToast('请先选择样本', 'warning'); return null; }
  try {
    const result = await mainDatasetApi.generateOutput(sampleId)
    // 更新选中样本的输出
    if (state.selectedSample && state.selectedSample['样本编号'] === sampleId) {
      state.selectedSample['被测模型输出'] = result.modelOutput
    }
    // 同步到列表
    const found = state.importedSamples.items.find(s => s['样本编号'] === sampleId)
    if (found) found['被测模型输出'] = result.modelOutput
    showToast('生成完成', 'success')
    return result
  } catch (e) {
    showToast('生成失败: ' + e.message, 'error')
    return null
  }
}

async function evaluateImportedSample(sampleId) {
  if (!sampleId) { showToast('请先选择样本', 'warning'); return null; }
  try {
    const result = await mainDatasetApi.evaluateSample(sampleId)
    // 更新样本的评分字段
    if (state.selectedSample && state.selectedSample['样本编号'] === sampleId) {
      state.selectedSample['评分结果'] = result['评分结果']
      state.selectedSample['得分'] = result['得分']
      state.selectedSample['问题说明'] = result['问题说明']
    }
    // 同步到列表
    const found = state.importedSamples.items.find(s => s['样本编号'] === sampleId)
    if (found) {
      found['评分结果'] = result['评分结果']
      found['得分'] = result['得分']
      found['问题说明'] = result['问题说明']
    }
    // 从 raw 提取16维度得分（后端返回的是平铺键值，如 match_accuracy: 85）
    const raw = result.raw || {}
    const dimScores = {}
    DIM_KEYS.forEach(k => {
      if (raw[k] != null) {
        dimScores[k] = { score: raw[k] }
      }
    })
    // 添加到评测结果列表（用于 EvalResultCard / DimensionGraph）
    const evalEntry = {
      sample: state.selectedSample ? { ...state.selectedSample } : { id: sampleId },
      sampleId,
      scores: {
        overall: {
          score: raw.overall_score ?? result['得分'],
          conclusion: raw.conclusion || result['评分结果'],
          risk_level: raw.risk_level || '--',
          review_required: raw.review_required !== undefined ? raw.review_required : false,
        },
        sixteen_dimensions: dimScores,
      },
      dimension_scores: dimScores,
      problems: { types: raw.problem_types || [] },
      evidence: raw.evidence || '',
      suggestion: raw.suggestion || result['问题说明'] || '',
    }
    // 移除旧的结果
    state.importedEvalResults = state.importedEvalResults.filter(
      r => r.sampleId !== sampleId
    )
    state.importedEvalResults.unshift(evalEntry)
    showToast('评测完成', 'success')
    return evalEntry
  } catch (e) {
    showToast('评测失败: ' + e.message, 'error')
    return null
  }
}

function selectImportedSample(sample) {
  state.selectedSample = { ...sample }
  saveSession()
}

async function exportDataset(format) {
  try {
    mainDatasetApi.downloadExport(format)
    showToast('导出已开始', 'success')
  } catch (e) {
    showToast('导出失败', 'error')
  }
}

// ---------- 导出 composable ----------
export function useAppState() {
  return {
    state,
    // 工具
    showToast,
    api,
    phaseId,
    PHASE_NAMES,
    debounce,
    saveSession,
    restoreSession,
    // 数据加载
    loadDatasets,
    loadSamples,
    loadPhaseSummary,
    loadSampleTypes,
    loadEvalResults,
    checkHealth,
    // 评测
    selectSample,
    generateSampleOutput,
    runSingleEval,
    runBatchEvalNext,
    stopBatch,
    pauseBatch,
    resumeBatch,
    // 导出
    exportWord,
    // 计算属性
    batchProgress,
    kpiData,
    computeLocalSummary,
    // 切换
    switchPhase,
    // 数据集生成
    fetchCandidateCount,
    generateDatasetAPI,
    saveDatasetAPI,
    fetchDimensionSummary,
    // 导入数据集
    importDataset,
    loadImportedDataset,
    loadImportedSamples,
    generateImportedOutput,
    evaluateImportedSample,
    selectImportedSample,
    exportDataset,
  };
}
