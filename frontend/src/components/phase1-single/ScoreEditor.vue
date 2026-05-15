<template>
  <div class="se-root">
    <label class="se-label">评分结果</label>
    <div class="se-row">
      <div class="se-field">
        <span class="se-fd-label">结果</span>
        <div class="se-pills">
          <button
            v-for="opt in ['合格', '有条件合格', '不合格', '需复核']"
            :key="opt"
            class="se-pill"
            :class="{ active: result === opt, [pillClass(opt)]: true }"
            @click="$emit('update:result', opt)"
          >{{ opt }}</button>
        </div>
      </div>
    </div>
    <div class="se-row">
      <div class="se-field">
        <span class="se-fd-label">得分 (0-100)</span>
        <input
          class="se-input"
          type="number" min="0" max="100"
          :value="score"
          @input="$emit('update:score', Number($event.target.value))"
          placeholder="85"
        />
      </div>
    </div>
    <div class="se-field">
      <span class="se-fd-label">问题说明</span>
      <textarea
        class="se-textarea"
        :value="note"
        @input="$emit('update:note', $event.target.value)"
        placeholder="可选：记录发现的问题..."
        rows="3"
      ></textarea>
    </div>
  </div>
</template>

<script setup>
defineProps({
  result: { type: String, default: '' },
  score: { type: Number, default: 0 },
  note: { type: String, default: '' },
})
defineEmits(['update:result', 'update:score', 'update:note'])

function pillClass(opt) {
  return {
    '合格': 'pill-pass',
    '有条件合格': 'pill-warn',
    '不合格': 'pill-fail',
    '需复核': 'pill-review',
  }[opt] || ''
}
</script>

<style scoped>
.se-root { display: flex; flex-direction: column; gap: 12px; }
.se-label { font-size: 13px; font-weight: 600; color: #1e293b; }
.se-row { display: flex; gap: 16px; }
.se-field { display: flex; flex-direction: column; gap: 6px; flex: 1; }
.se-fd-label { font-size: 12px; color: #64748b; }
.se-pills { display: flex; gap: 6px; flex-wrap: wrap; }
.se-pill {
  padding: 4px 12px; border-radius: 9999px; font-size: 12px; font-weight: 500;
  border: 1px solid #e2e8f0; background: #fff; color: #64748b; cursor: pointer;
  transition: all .15s;
}
.se-pill:hover { border-color: #94a3b8; }
.se-pill.active { color: #fff; }
.se-pill.pill-pass.active { background: #16a34a; border-color: #16a34a; }
.se-pill.pill-warn.active { background: #d97706; border-color: #d97706; }
.se-pill.pill-fail.active { background: #dc2626; border-color: #dc2626; }
.se-pill.pill-review.active { background: #4f46e5; border-color: #4f46e5; }
.se-input {
  width: 100px; padding: 6px 10px; font-size: 14px; font-weight: 600;
  border: 1px solid #e2e8f0; border-radius: 6px; color: #0f172a;
}
.se-input:focus { outline: none; border-color: #2563eb; }
.se-textarea {
  width: 100%; padding: 8px 12px; font-size: 13px; line-height: 1.6;
  color: #334155; background: #f8fafc; border: 1px solid #e2e8f0;
  border-radius: 6px; resize: vertical;
}
.se-textarea:focus { outline: none; border-color: #2563eb; }
</style>
