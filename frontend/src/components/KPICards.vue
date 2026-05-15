<template>
  <div id="kpiCards" class="kpi-grid">
    <div class="kpi-card kpi-primary">
      <div class="kpi-label">综合得分</div>
      <div class="kpi-value">{{ kpiData?.overall || '--' }}</div>
    </div>
    <div class="kpi-card kpi-success">
      <div class="kpi-label">评测结论</div>
      <div class="kpi-value">{{ kpiData?.conclusion || '--' }}</div>
    </div>
    <div class="kpi-card kpi-danger">
      <div class="kpi-label">风险等级</div>
      <div class="kpi-value">{{ kpiData?.risk || '--' }}</div>
    </div>
    <div class="kpi-card kpi-warning">
      <div class="kpi-label">最低维度</div>
      <div class="kpi-value">{{ kpiData?.minDim || '--' }}</div>
    </div>
    <div class="kpi-card kpi-accent">
      <div class="kpi-label">通过率</div>
      <div class="kpi-value">{{ kpiData?.passRate || '--' }}</div>
    </div>
  </div>
</template>

<script setup>
import { inject } from 'vue'
const { kpiData } = inject('appState')
</script>
