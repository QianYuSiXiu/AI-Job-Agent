<script setup>
defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'submit'])
</script>

<template>
  <div class="rag-question-box">
    <label>用户问题</label>
    <textarea
      :value="modelValue"
      rows="4"
      placeholder="例如：请介绍一下你的项目中如何使用 Redis 解决并发问题？"
      @input="emit('update:modelValue', $event.target.value)"
    />
    <div class="submit-row">
      <button class="primary-button" :disabled="loading" @click="emit('submit')">
        {{ loading ? 'AI 回答中...' : 'AI 回答' }}
      </button>
    </div>
  </div>
</template>
