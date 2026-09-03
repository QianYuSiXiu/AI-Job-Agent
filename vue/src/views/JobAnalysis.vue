<script setup>
import { ref } from 'vue'
import JobInputForm from '../components/JobInputForm.vue'
import SkillGapPanel from '../components/SkillGapPanel.vue'
import ResumeContextPanel from '../components/ResumeContextPanel.vue'
import ToolResultPanel from '../components/ToolResultPanel.vue'
import FinalReportPanel from '../components/FinalReportPanel.vue'
import { runWorkflow } from '../api/agent.js'

const userId = ref('user001')
const resumeText = ref('')
const jdText = ref('')
const loading = ref(false)
const error = ref('')
const result = ref(null)

async function handleAnalyze() {
  if (!userId.value.trim()) {
    error.value = '请填写用户 ID。'
    return
  }

  if (!resumeText.value.trim()) {
    error.value = '请填写简历文本。'
    return
  }

  if (!jdText.value.trim()) {
    error.value = '请填写岗位 JD 文本。'
    return
  }

  loading.value = true
  error.value = ''
  result.value = null

  try {
    const response = await runWorkflow({
      user_id: userId.value.trim(),
      resume_text: resumeText.value.trim(),
      jd_text: jdText.value.trim(),
    })

    const data = response.data
    if (!data || !data.final_report) {
      throw new Error('Agent 未生成有效分析结果，请重新尝试。')
    }

    result.value = data
  } catch (err) {
    error.value = err.message || '分析失败，请重试。'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="page-shell">
    <section class="panel-header">
      <div>
        <p class="eyebrow">AI 求职分析</p>
        <h1>AI Job Agent</h1>
      </div>
    </section>

    <section class="content-panel">
      <JobInputForm
        :user-id="userId"
        :resume-text="resumeText"
        :jd-text="jdText"
        :loading="loading"
        @update:user-id="userId = $event"
        @update:resume-text="resumeText = $event"
        @update:jd-text="jdText = $event"
        @submit="handleAnalyze"
      />
    </section>

    <div v-if="error" class="inline-alert error">
      {{ error }}
    </div>

    <div v-if="result" class="result-grid">
      <SkillGapPanel :skills="result.missing_skills || []" />
      <ResumeContextPanel :content="result.retrieved_resume_chunks || ''" />
      <ToolResultPanel :content="result.tool_search_results || ''" />
      <FinalReportPanel :report="result.final_report || ''" />
    </div>
  </div>
</template>
