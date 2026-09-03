<script setup>
defineProps({
  userId: {
    type: String,
    default: '',
  },
  resumeText: {
    type: String,
    default: '',
  },
  jdText: {
    type: String,
    default: '',
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:user-id', 'update:resume-text', 'update:jd-text', 'submit'])
</script>

<template>
  <div class="job-form">
    <div class="field-group">
      <label for="user-id">用户 ID</label>
      <input
        id="user-id"
        :value="userId"
        type="text"
        placeholder="例如：user001"
        @input="emit('update:user-id', $event.target.value)"
      />
    </div>

    <div class="field-group">
      <label for="resume-text">我的简历</label>
      <textarea
        id="resume-text"
        :value="resumeText"
        rows="10"
        placeholder="请粘贴完整简历文本，包含项目经历、技能栈、教育背景等。"
        @input="emit('update:resume-text', $event.target.value)"
      />
    </div>

    <div class="field-group">
      <label for="jd-text">目标岗位 JD</label>
      <textarea
        id="jd-text"
        :value="jdText"
        rows="10"
        placeholder="请粘贴目标岗位的职责、要求与技术栈描述。"
        @input="emit('update:jd-text', $event.target.value)"
      />
    </div>

    <div class="submit-row">
      <button class="primary-button" :disabled="loading" @click="emit('submit')">
        {{ loading ? 'AI 正在分析...' : '开始 AI 分析' }}
      </button>
    </div>
  </div>
</template>
