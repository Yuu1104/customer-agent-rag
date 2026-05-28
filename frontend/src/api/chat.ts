import { http } from './http'
import type { ChatRequest, ChatResponse } from '@/types/chat'

export async function sendChatMessage(payload: ChatRequest): Promise<ChatResponse> {
  const response = await http.post<ChatResponse>('/api/chat', payload)
  return response.data
}
