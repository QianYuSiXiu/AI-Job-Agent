<script setup>
defineProps({
  skills: {
    type: Array,
    default: () => [],
  },
})
</script>

<template>
  <div class="result-card">
    <div class="card-header">
      <h3>技能缺口</h3>
    </div>

    <div v-if="skills && skills.length" class="skill-list">
      <span v-for="(skill, index) in skills" :key="`${skill}-${index}`" class="skill-tag">
        {{ skill }}
      </span>
    </div>

    <div v-else class="empty-state">暂无技能缺口数据</div>
  </div>
</template>
