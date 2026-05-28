<script setup lang="ts">
defineProps<{
  subQuestions: string[]
}>()
</script>

<template>
  <section class="info-panel decomposer-card animate-slide-up delay-100">
    <h3>Decomposer 子问题</h3>
    <el-empty v-if="!subQuestions?.length" description="暂无子问题" />
    <ol v-else class="sub-question-list">
      <li v-for="item in subQuestions" :key="item">{{ item }}</li>
    </ol>
  </section>
</template>
