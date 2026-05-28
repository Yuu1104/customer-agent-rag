<script setup lang="ts">
import {
  CircleCheckFilled,
  Connection,
  Cpu,
  DataAnalysis,
  Document,
  Search,
  Service,
  Setting,
} from '@element-plus/icons-vue'

import RoutePanel from './RoutePanel.vue'
import SubQuestionPanel from './SubQuestionPanel.vue'
import VerifyPanel from './VerifyPanel.vue'
import SourceList from '@/components/evidence/SourceList.vue'
import type { ChatResponse } from '@/types/chat'

defineProps<{
  result: ChatResponse | null
}>()

const flowSteps = [
  { name: 'Router', label: '意图识别', icon: Setting, tone: 'router' },
  { name: 'Decomposer', label: '问题拆解', icon: Connection, tone: 'decomposer' },
  { name: 'Retrieval', label: '证据检索', icon: Search, tone: 'retrieval' },
  { name: 'Verifier', label: '可信校验', icon: CircleCheckFilled, tone: 'verifier' },
]
</script>

<template>
  <section class="agent-workspace">
    <div class="section-header workspace-header">
      <div class="section-title-inline">
        <DataAnalysis class="section-icon workspace-section-icon" />
        <h2>Agent 控制台</h2>
      </div>
      <span class="debug-pill">Debug Mode</span>
    </div>

    <div v-if="!result" class="workspace-empty">
      <div class="agent-avatar compact animate-float">
        <Cpu class="agent-main-icon" />
        <i />
      </div>
      <strong>系统空闲中</strong>
      <span>等待前端请求触发工作流运转，这里会展示 Router、Decomposer、Retrieval 和 Verifier。</span>
      <div class="workspace-skeleton">
        <span />
        <span />
        <span />
      </div>
    </div>

    <div v-else class="workspace-results">
      <div class="agent-flow animate-slide-up">
        <div
          v-for="(step, index) in flowSteps"
          :key="step.name"
          class="flow-step"
          :class="[`flow-${step.tone}`, `delay-${index * 100}`]"
        >
          <div class="flow-node">
            <component :is="step.icon" />
          </div>
          <div class="flow-copy">
            <strong>{{ step.name }}</strong>
            <span>{{ step.label }}</span>
          </div>
        </div>
      </div>

      <div class="workspace-status animate-slide-up delay-200">
        <Service class="workspace-status-icon" />
        <div>
          <strong>工作流执行完成</strong>
          <span>已生成回答、证据和校验结果，可继续展开下方模块查看细节。</span>
        </div>
        <Document class="workspace-status-doc" />
      </div>

      <div class="panel-grid">
        <RoutePanel :route="result.route" :product="result.product" :language="result.language" />
        <VerifyPanel :verify="result.verify" />
      </div>
      <SubQuestionPanel :sub-questions="result.sub_questions" />
      <SourceList :sources="result.sources" />
    </div>
  </section>
</template>
