export interface VerifyResult {
  answered_all: boolean
  grounded: boolean
  hallucination_risk: 'low' | 'medium' | 'high' | string
  need_fallback: boolean
  issues: string[]
}

export interface ChatSource {
  chunk_id: string
  text: string
  metadata: Record<string, unknown>
  distance?: number | null
  score?: number | null
  rrf_score?: number | null
  rerank_score?: number | null
  source?: string | null
}

export interface ChatRequest {
  question: string
  product?: string | null
  language?: string | null
  top_k?: number
}

export interface ChatResponse {
  question: string
  answer: string
  sources: ChatSource[]
  product?: string | null
  language?: string | null
  route?: Record<string, unknown> | null
  sub_questions: string[]
  verify?: VerifyResult | null
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}
