export interface RetrieveDebugItem {
  chunk_id: string
  text: string
  metadata: Record<string, unknown>
  score?: number | null
  bm25_score?: number | null
  vector_score?: number | null
  distance?: number | null
  rrf_score?: number | null
  rerank_score?: number | null
  source?: string | null
}

export interface RetrieveDebugRequest {
  query: string
  product?: string | null
  language?: string | null
  top_k?: number
}

export interface RetrieveDebugResponse {
  query: string
  bm25_results: RetrieveDebugItem[]
  vector_results: RetrieveDebugItem[]
  hybrid_candidates: RetrieveDebugItem[]
  ranked_results: RetrieveDebugItem[]
  reranked_results: RetrieveDebugItem[]
}
