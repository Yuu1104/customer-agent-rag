<script setup lang="ts">
import { ref } from 'vue'

import AgentWorkspace from '@/components/agent/AgentWorkspace.vue'
import ChatWindow from '@/components/chat/ChatWindow.vue'
import { sendChatMessage } from '@/api/chat'
import type { ChatMessage, ChatResponse } from '@/types/chat'

const messages = ref<ChatMessage[]>([])
const currentResult = ref<ChatResponse | null>(null)
const loading = ref(false)
const errorMessage = ref('')
const thinkingStep = ref(0)

let thinkingTimers: number[] = []

function startThinking() {
  thinkingTimers.forEach((timer) => window.clearTimeout(timer))
  thinkingTimers = []
  thinkingStep.value = 1
  thinkingTimers.push(window.setTimeout(() => { thinkingStep.value = 2 }, 800))
  thinkingTimers.push(window.setTimeout(() => { thinkingStep.value = 3 }, 1600))
  thinkingTimers.push(window.setTimeout(() => { thinkingStep.value = 4 }, 2400))
}

function stopThinking() {
  thinkingTimers.forEach((timer) => window.clearTimeout(timer))
  thinkingTimers = []
  thinkingStep.value = 0
}

async function handleSend(question: string) {
  const trimmedQuestion = question.trim()
  if (!trimmedQuestion || loading.value) return

  errorMessage.value = ''
  messages.value.push({ role: 'user', content: trimmedQuestion })
  loading.value = true
  startThinking()

  try {
    const result = await sendChatMessage({
      question: trimmedQuestion,
      top_k: 5,
    })

    currentResult.value = result
    messages.value.push({
      role: 'assistant',
      content: result.answer || '根据当前知识库，暂时无法可靠回答该问题。',
    })
  } catch (error) {
    const reason = error instanceof Error ? error.message : '请求失败，请检查后端服务是否启动。'
    errorMessage.value = reason
    messages.value.push({
      role: 'assistant',
      content: '请求失败，请检查后端服务或稍后重试。',
    })
  } finally {
    loading.value = false
    stopThinking()
  }
}
</script>

<template>
  <div class="chat-page">
    <ChatWindow
      :messages="messages"
      :loading="loading"
      :thinking-step="thinkingStep"
      @send="handleSend"
    />
    <section class="workspace-column">
      <el-alert v-if="errorMessage" :title="errorMessage" type="error" show-icon />
      <AgentWorkspace :result="currentResult" />
    </section>
  </div>
</template>
