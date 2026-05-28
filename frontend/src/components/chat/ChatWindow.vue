<script setup lang="ts">
import { computed, ref } from 'vue'
import {
  ArrowRight,
  ChatDotRound,
  Lightning,
  Loading,
  MagicStick,
  Service,
  Tools,
  UserFilled,
} from '@element-plus/icons-vue'

import type { ChatMessage } from '@/types/chat'

const props = defineProps<{
  messages: ChatMessage[]
  loading: boolean
  thinkingStep: number
}>()

const emit = defineEmits<{
  send: [question: string]
}>()

const input = ref('')

const examples = [
  {
    text: '空调遥控器怎么装电池？装好没反应？',
    icon: Lightning,
    tone: 'amber',
  },
  {
    text: '发电机无法启动，我应该检查哪些地方？',
    icon: Tools,
    tone: 'blue',
  },
  {
    text: 'What should I do if the indicator flashes?',
    icon: MagicStick,
    tone: 'indigo',
  },
]

const thinkingSteps = [
  { title: 'Router 分析问题意图', tone: 'router' },
  { title: 'Decomposer 拆解多跳子问题', tone: 'decomposer' },
  { title: 'Retrieval 混合检索手册证据', tone: 'retrieval' },
  { title: 'Verifier 校验回答可信度', tone: 'verifier' },
]

const hasMessages = computed(() => props.messages.length > 0)

function handleSend() {
  const question = input.value.trim()
  if (!question || props.loading) return

  emit('send', question)
  input.value = ''
}
</script>

<template>
  <section class="chat-window">
    <div class="section-header chat-section-header">
      <div class="section-title-inline">
        <ChatDotRound class="section-icon ai-section-icon" />
        <h2>多模态对话区</h2>
      </div>
      <el-tag type="primary" effect="plain">Agent Workflow</el-tag>
    </div>

    <div class="message-list">
      <div v-if="!hasMessages" class="empty-chat">
        <div class="agent-avatar animate-float">
          <Service class="agent-main-icon" />
          <i />
        </div>
        <strong>我是您的售后排障智能体</strong>
        <span>我已接入企业级 RAG 知识库，可以帮您分析设备故障、查询图文手册并提供维修指引。</span>

        <div class="suggested-list">
          <button
            v-for="item in examples"
            :key="item.text"
            class="suggested-item"
            :class="`suggested-${item.tone}`"
            type="button"
            @click="emit('send', item.text)"
          >
            <span class="suggested-icon">
              <component :is="item.icon" />
            </span>
            <span class="suggested-text">{{ item.text }}</span>
            <ArrowRight class="suggested-arrow" />
          </button>
        </div>
      </div>

      <article v-for="(message, index) in messages" :key="index" class="message-row" :class="message.role">
        <div class="message-avatar" :class="message.role">
          <UserFilled v-if="message.role === 'user'" />
          <Service v-else />
        </div>
        <div class="message" :class="message.role">
          <span class="message-role">{{ message.role === 'user' ? 'User' : 'Agent' }}</span>
          <p>{{ message.content }}</p>
        </div>
      </article>

      <div v-if="loading" class="thinking-loader">
        <div class="thinking-head">
          <Loading class="thinking-loading-icon" />
          <strong>Agent 正在思考</strong>
        </div>
        <ol>
          <li
            v-for="(step, index) in thinkingSteps"
            :key="step.title"
            :class="[{ active: thinkingStep >= index + 1 }, `thinking-${step.tone}`]"
          >
            <span>{{ index + 1 }}</span>
            {{ step.title }}
          </li>
        </ol>
      </div>
    </div>

    <div class="input-area">
      <el-input
        v-model="input"
        type="textarea"
        :rows="2"
        maxlength="2000"
        show-word-limit
        placeholder="在此输入故障现象或问题，Ctrl + Enter 发送"
        @keydown.ctrl.enter.prevent="handleSend"
      />
      <el-button type="primary" :loading="loading" @click="handleSend">发送</el-button>
    </div>
  </section>
</template>
