<script setup>
import { ref } from 'vue'

defineProps({
  content: {
    type: String,
    default: '',
  },
})

const expanded = ref(false)
</script>

<template>
  <div class="result-card">
    <div class="card-header with-action">
      <h3>Tool 搜索结果</h3>
      <button class="ghost-button" @click="expanded = !expanded">
        {{ expanded ? '收起' : '展开' }}
      </button>
    </div>

    <div v-if="content && expanded" class="text-block">
      {{ content }}
    </div>

    <div v-else-if="!content" class="empty-state">暂无 Tool 结果</div>
    <div v-else class="empty-state muted">已折叠结果内容</div>
  </div>
</template>
