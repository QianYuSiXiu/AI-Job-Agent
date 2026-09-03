import { createRouter, createWebHistory } from 'vue-router'
import JobAnalysis from '../views/JobAnalysis.vue'
import ResumeChat from '../views/ResumeChat.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/analysis' },
    {
      path: '/analysis',
      name: 'analysis',
      component: JobAnalysis,
    },
    {
      path: '/resume-chat',
      name: 'resume-chat',
      component: ResumeChat,
    },
  ],
})

export default router
