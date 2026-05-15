<template>
  <div class="stepper-bar">
    <div class="stepper-bar-inner" id="stepper" role="tablist">
      <template v-for="(p, idx) in phases" :key="p.id || idx">
        <div class="stepper-step" :class="{ active: isActive('phase' + p.id) }"
             role="tab" :aria-selected="isActive('phase' + p.id)"
             :aria-label="p.name" tabindex="0"
             @click="handleClick('phase' + p.id)"
             @keydown="handleKeydown($event, 'phase' + p.id)">
          <span class="step-num">{{ p.id }}</span>
          <span class="step-label">{{ p.name || '阶段' + p.id }}</span>
        </div>
        <span v-if="idx < phases.length - 1" class="stepper-connector"
              :class="{ active: isActive('phase' + p.id) }"></span>
      </template>
    </div>
  </div>
</template>

<script setup>
import { inject, computed } from 'vue'

const { state } = inject('appState')
const emit = defineEmits(['change-phase'])

const phases = computed(() => {
  const ds = state.datasets
  if (!ds) return []
  return Object.values(ds).sort((a, b) => a.id - b.id)
})

function isActive(key) { return state.currentPhase === key }

function handleClick(key) {
  if (key !== state.currentPhase) emit('change-phase', key)
}

function handleKeydown(e, key) {
  if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); handleClick(key) }
}
</script>
