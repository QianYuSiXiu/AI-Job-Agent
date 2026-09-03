<script setup>
defineProps({
  report: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <div class="result-card final-report">
    <div class="card-header">
      <h3>最终分析报告</h3>
    </div>

    <div v-if="report" class="markdown-block">
      {{ report }}
    </div>

    <div v-else class="empty-state">暂无最终分析报告</div>
  </div>
</template>
