<script setup lang="ts">
import type { VerifyResult } from '@/types/chat'

defineProps<{
  verify?: VerifyResult | null
}>()

function riskType(risk?: string) {
  if (risk === 'low') return 'success'
  if (risk === 'medium') return 'warning'
  if (risk === 'high') return 'danger'
  return 'info'
}
</script>

<template>
  <section class="info-panel verifier-card animate-slide-up delay-300">
    <h3>Verifier 校验</h3>
    <el-empty v-if="!verify" description="暂无校验结果" />
    <template v-else>
      <div class="verify-grid">
        <span>回答完整</span>
        <el-tag :type="verify.answered_all ? 'success' : 'warning'">
          {{ verify.answered_all ? '是' : '否' }}
        </el-tag>
        <span>证据支撑</span>
        <el-tag :type="verify.grounded ? 'success' : 'danger'">
          {{ verify.grounded ? '是' : '否' }}
        </el-tag>
        <span>幻觉风险</span>
        <el-tag :type="riskType(verify.hallucination_risk)">
          {{ verify.hallucination_risk }}
        </el-tag>
        <span>是否兜底</span>
        <el-tag :type="verify.need_fallback ? 'danger' : 'info'">
          {{ verify.need_fallback ? '是' : '否' }}
        </el-tag>
      </div>
      <el-alert
        v-if="verify.issues?.length"
        class="issues"
        type="warning"
        show-icon
        :closable="false"
        :title="verify.issues.join('；')"
      />
    </template>
  </section>
</template>
