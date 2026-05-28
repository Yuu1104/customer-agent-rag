<script setup lang="ts">
const props = defineProps<{
  route?: Record<string, unknown> | null
  product?: string | null
  language?: string | null
}>()

function displayValue(value: unknown) {
  if (value === undefined || value === null || value === '') return 'unknown'
  return String(value)
}
</script>

<template>
  <section class="info-panel router-card animate-slide-up">
    <h3>Router 结果</h3>
    <el-descriptions :column="1" size="small" border>
      <el-descriptions-item label="产品">
        {{ displayValue(props.product ?? props.route?.product) }}
      </el-descriptions-item>
      <el-descriptions-item label="语言">
        {{ displayValue(props.language ?? props.route?.language) }}
      </el-descriptions-item>
      <el-descriptions-item label="问题类型">
        {{ displayValue(props.route?.question_type) }}
      </el-descriptions-item>
      <el-descriptions-item label="需要 RAG">
        <el-tag :type="props.route?.need_rag ? 'success' : 'info'">
          {{ displayValue(props.route?.need_rag) }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="需要拆解">
        <el-tag :type="props.route?.need_decompose ? 'warning' : 'info'">
          {{ displayValue(props.route?.need_decompose) }}
        </el-tag>
      </el-descriptions-item>
    </el-descriptions>
  </section>
</template>
