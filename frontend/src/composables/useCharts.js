/** Chart.js 生命周期管理 */
import { Chart } from 'chart.js';
import { DIM_KEYS, DIM_LABELS, LEGACY_DIM_KEYS, LEGACY_DIM_LABELS } from '../utils/dimension-config.js';

const instances = [];

export function useCharts() {
  function track(chart) {
    if (chart) instances.push(chart);
  }

  function untrack(chart) {
    if (!chart) return;
    const idx = instances.indexOf(chart);
    if (idx >= 0) instances.splice(idx, 1);
  }

  function destroyAll() {
    for (const c of instances) {
      try { c.destroy(); } catch (e) { /* ignore */ }
    }
    instances.length = 0;
  }

  /** 创建雷达图 */
  function createRadarChart(canvasId, scores, baseline, options = {}) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return null;

    const existing = Chart.getChart(canvas);
    if (existing) existing.destroy();

    const isDark = document.documentElement.dataset.theme === 'dark';
    const palette = {
      grid: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)',
      tick: isDark ? '#64748B' : '#9CA3AF',
      label: isDark ? '#94A3B8' : '#6B7280',
      mainFill: isDark ? 'rgba(59,130,246,0.2)' : 'rgba(37,99,235,0.15)',
      mainStroke: isDark ? '#3B82F6' : '#2563EB',
      mainPoint: isDark ? '#60A5FA' : '#3B82F6',
      baseFill: isDark ? 'rgba(148,163,184,0.1)' : 'rgba(156,163,175,0.1)',
      baseStroke: isDark ? '#94A3B8' : '#9CA3AF',
      basePoint: isDark ? '#94A3B8' : '#9CA3AF',
      tooltipBg: isDark ? 'rgba(15,23,42,0.95)' : 'rgba(255,255,255,0.95)',
      tooltipTitle: isDark ? '#F1F5F9' : '#111827',
      tooltipBody: isDark ? '#94A3B8' : '#6B7280',
    };

    // Auto-detect which dimension key set to use
    const hasNewKeys = scores && DIM_KEYS.some(k => scores[k] != null)
    const hasLegacyKeys = scores && LEGACY_DIM_KEYS.some(k => scores[k] != null)
    const useLegacy = hasLegacyKeys && !hasNewKeys
    const dimLabels = useLegacy ? LEGACY_DIM_LABELS : DIM_LABELS
    const dimKeys = useLegacy ? LEGACY_DIM_KEYS : DIM_KEYS

    const mainData = dimKeys.map(k => scores?.[k]?.score ?? scores?.[k] ?? 0);
    const datasets = [{
      label: options.mainLabel || '当前评测结果',
      data: mainData,
      backgroundColor: palette.mainFill,
      borderColor: palette.mainStroke,
      pointBackgroundColor: palette.mainPoint,
      pointBorderColor: palette.mainPoint,
      borderWidth: 2,
    }];

    if (baseline && Object.keys(baseline).length) {
      const baseHasNewKeys = baseline && DIM_KEYS.some(k => baseline[k] != null)
      const baseUseLegacy = !baseHasNewKeys && baseline && LEGACY_DIM_KEYS.some(k => baseline[k] != null)
      const baseDimKeys = baseUseLegacy ? LEGACY_DIM_KEYS : DIM_KEYS
      const baseData = baseDimKeys.map(k => baseline?.[k]?.score ?? baseline?.[k] ?? baseline?.mean ?? 0);
      datasets.push({
        label: options.baselineLabel || '阶段均值基线',
        data: baseData,
        backgroundColor: palette.baseFill,
        borderColor: palette.baseStroke,
        pointBackgroundColor: palette.basePoint,
        pointBorderColor: palette.basePoint,
        borderWidth: 1,
        borderDash: [4, 4],
      });
    }

    const chart = new Chart(canvas, {
      type: 'radar',
      data: { labels: dimLabels, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        scales: {
          r: {
            min: 0, max: 100, ticks: { stepSize: 20, color: palette.tick, backdropColor: 'transparent' },
            grid: { color: palette.grid },
            pointLabels: { color: palette.label, font: { size: 11 } },
          },
        },
        plugins: {
          tooltip: {
            backgroundColor: palette.tooltipBg,
            titleColor: palette.tooltipTitle,
            bodyColor: palette.tooltipBody,
          },
        },
      },
    });

    track(chart);
    return chart;
  }

  /** 创建横向柱状趋势图 */
  function createTrendChart(canvasId, dimsList) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return null;

    const existing = Chart.getChart(canvas);
    if (existing) existing.destroy();

    const isDark = document.documentElement.dataset.theme === 'dark';
    const tickColor = isDark ? '#64748B' : '#9CA3AF';
    const labelColor = isDark ? '#94A3B8' : '#6B7280';
    const gridColor = isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)';
    const greenBg = isDark ? 'rgba(52,211,153,0.45)' : 'rgba(34,184,75,0.45)';
    const amberBg = isDark ? 'rgba(245,158,11,0.45)' : 'rgba(245,158,11,0.45)';
    const redBg = isDark ? 'rgba(248,113,113,0.45)' : 'rgba(242,68,58,0.45)';
    const greenStroke = isDark ? '#34d399' : '#22b84b';
    const amberStroke = '#f59e0b';
    const redStroke = isDark ? '#f87171' : '#f2443a';

    // Auto-detect dimension key set from dimsList
    const firstKey = (dimsList || [])[0]?.key
    const useLegacy = firstKey && LEGACY_DIM_KEYS.includes(firstKey)
    const labels = useLegacy ? LEGACY_DIM_LABELS : DIM_LABELS
    const keys = useLegacy ? LEGACY_DIM_KEYS : DIM_KEYS
    const dimMap = {};
    (dimsList || []).forEach(d => { dimMap[d.key] = d.mean; });

    const chart = new Chart(canvas, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: '各维度均值',
          data: keys.map(k => dimMap[k] || 0),
          backgroundColor: keys.map(k => {
            const v = dimMap[k] || 0;
            return v >= 80 ? greenBg : v >= 60 ? amberBg : redBg;
          }),
          borderColor: keys.map(k => {
            const v = dimMap[k] || 0;
            return v >= 80 ? greenStroke : v >= 60 ? amberStroke : redStroke;
          }),
          borderWidth: 1,
        }],
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { min: 0, max: 100, ticks: { stepSize: 20, color: tickColor }, grid: { color: gridColor } },
          y: { ticks: { color: labelColor, font: { size: 12 } }, grid: { display: false } },
        },
        plugins: { legend: { display: false } },
      },
    });

    track(chart);
    return chart;
  }

  return { createRadarChart, createTrendChart, destroyAll, track };
}
