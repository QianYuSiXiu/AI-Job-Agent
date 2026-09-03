<script setup>
import { ref } from 'vue'
import RagQuestionInput from '../components/RagQuestionInput.vue'
import RagAnswerPanel from '../components/RagAnswerPanel.vue'
import { uploadResume, queryResume } from '../api/rag.js'

const userId = ref('user001')
const question = ref('请总结一下我的项目经历和核心技术栈。')
const selectedFile = ref(null)
const fileLabel = ref('未选择 PDF')
const uploadMessage = ref('')
const answer = ref('')
const retrievedContext = ref('')
const loading = ref(false)
const uploadLoading = ref(false)
const error = ref('')

function onFileChange(event) {
  const file = event.target.files?.[0]
  if (!file) return

  selectedFile.value = file
  fileLabel.value = file.name
}

async function handleUpload() {
  if (!userId.value.trim()) {
    error.value = '请填写用户 ID。'
    return
  }

  if (!selectedFile.value) {
    error.value = '请选择一份 PDF 简历文件。'
    return
  }

  uploadLoading.value = true
  error.value = ''
  uploadMessage.value = ''

  try {
    const response = await uploadResume({
      user_id: userId.value.trim(),
      file: selectedFile.value,
    })

    uploadMessage.value = response.data?.message || '简历上传成功。'
  } catch (err) {
    error.value = err.message || '简历上传失败。'
  } finally {
    uploadLoading.value = false
  }
}

async function handleAsk() {
  if (!userId.value.trim()) {
    error.value = '请填写用户 ID。'
    return
  }

  if (!question.value.trim()) {
    error.value = '请填写问题内容。'
    return
  }

  loading.value = true
  error.value = ''
  answer.value = ''
  retrievedContext.value = ''

  try {
    const response = await queryResume({
      user_id: userId.value.trim(),
      question: question.value.trim(),
    })

    answer.value = response.data?.answer || ''
    retrievedContext.value = response.data?.retrieved_context || ''
  } catch (err) {
    error.value = err.message || '问答失败，请重试。'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="page-shell">
    <section class="panel-header">
      <div>
        <p class="eyebrow">简历 AI 问答</p>
        <h1>简历 AI 助手</h1>
      </div>
    </section>

    <section class="content-panel">
      <div class="upload-box">
        <div class="field-row">
          <label for="rag-user-id">用户 ID</label>
          <input id="rag-user-id" v-model="userId" type="text" placeholder="user001" />
        </div>

        <div class="upload-row">
          <label class="file-picker">
            <span>选择 PDF</span>
            <input type="file" accept="application/pdf" @change="onFileChange" />
          </label>
          <button class="secondary-button" :disabled="uploadLoading" @click="handleUpload">
            {{ uploadLoading ? '上传中...' : '上传并建立知识库' }}
          </button>
        </div>

        <div class="file-meta">{{ fileLabel }}</div>
        <div v-if="uploadMessage" class="inline-alert success">{{ uploadMessage }}</div>
      </div>

      <RagQuestionInput v-model="question" :loading="loading" @submit="handleAsk" />
    </section>

    <div v-if="error" class="inline-alert error">{{ error }}</div>

    <RagAnswerPanel :answer="answer" :retrieved-context="retrievedContext" />
  </div>
</template>
