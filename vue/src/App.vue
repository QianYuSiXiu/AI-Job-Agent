<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink, RouterView } from 'vue-router'
import { getHealthStatus } from './api/health.js'

const serviceStatus = ref('检测中...')
const serviceClass = ref('pending')

onMounted(async () => {
  try {
    const response = await getHealthStatus()
    const isOnline = response.data?.status === 'ok'
    serviceStatus.value = isOnline ? '在线' : '离线'
    serviceClass.value = isOnline ? 'online' : 'offline'
  } catch (error) {
    serviceStatus.value = '离线'
    serviceClass.value = 'offline'
  }
})
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-wrap">
        <div class="brand-icon">AI</div>
        <div>
          <div class="brand-name">AI Job Agent</div>
          <div class="brand-subtitle">智能求职分析与简历问答</div>
        </div>
      </div>

      <nav class="main-nav" aria-label="主导航">
        <RouterLink to="/analysis" class="nav-link">AI 求职分析</RouterLink>
        <RouterLink to="/resume-chat" class="nav-link">简历 AI 问答</RouterLink>
      </nav>

      <div class="status-pill" :class="serviceClass">
        <span class="status-dot" />
        Agent Service {{ serviceStatus }}
      </div>
    </header>

    <main class="main-view">
      <RouterView />
    </main>
  </div>
</template>
