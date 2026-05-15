<template>
  <div class="step-nav">
    <div
      v-for="(step, idx) in steps"
      :key="idx"
      class="step-item"
      :class="{
        active: idx === currentStep,
        completed: step.completed,
        clickable: step.completed && idx !== currentStep,
      }"
      @click="step.completed && idx !== currentStep && $emit('goStep', idx)"
    >
      <div class="step-circle">
        <span v-if="step.completed">&#10003;</span>
        <span v-else>{{ idx + 1 }}</span>
      </div>
      <div class="step-label">{{ step.label }}</div>
      <div v-if="idx < steps.length - 1" class="step-line" :class="{ done: step.completed }"></div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  currentStep: { type: Number, default: 0 },
  steps: { type: Array, default: () => [] },
})
defineEmits(['goStep'])
</script>

<style scoped>
.step-nav {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 20px 0;
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  margin-bottom: 20px;
}
.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  flex: 1;
  max-width: 160px;
  cursor: default;
}
.step-item.clickable { cursor: pointer; }
.step-circle {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  background: #f1f5f9;
  color: #94a3b8;
  border: 2px solid #e2e8f0;
  z-index: 1;
  transition: all .2s;
}
.step-item.active .step-circle {
  background: #2563eb;
  color: #fff;
  border-color: #2563eb;
}
.step-item.completed .step-circle {
  background: #10b981;
  color: #fff;
  border-color: #10b981;
}
.step-label {
  margin-top: 8px;
  font-size: 12px;
  color: #94a3b8;
  text-align: center;
  line-height: 1.3;
}
.step-item.active .step-label { color: #2563eb; font-weight: 600; }
.step-item.completed .step-label { color: #10b981; }
.step-line {
  position: absolute;
  top: 17px;
  left: calc(50% + 22px);
  width: calc(100% - 44px);
  height: 2px;
  background: #e2e8f0;
}
.step-line.done { background: #10b981; }
</style>
