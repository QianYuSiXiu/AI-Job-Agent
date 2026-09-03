<script setup>
defineProps({
  answer: {
    type: String,
    default: '',
  },
  retrievedContext: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <div class="rag-answer-panel">
    <div class="result-card">
      <div class="card-header">
        <h3>AI 回答</h3>
      </div>
      <div v-if="answer" class="markdown-block">
        {{ answer }}
      </div>
      <div v-else class="empty-state">暂无 AI 回答</div>
    </div>

    <div class="result-card">
      <div class="card-header">
        <h3>RAG 实际召回内容</h3>
      </div>
      <div v-if="retrievedContext" class="text-block">
        {{ retrievedContext }}
      </div>
      <div v-else class="empty-state">暂无召回内容</div>
    </div>
  </div>
</template>
