<script setup>
defineProps({
  content: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <div class="result-card">
    <div class="card-header">
      <h3>简历 RAG 检索结果</h3>
    </div>

    <div v-if="content" class="text-block">
      {{ content }}
    </div>

    <div v-else class="empty-state">暂无召回内容</div>
  </div>
</template>
