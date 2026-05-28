import { http } from './http'
import type { RetrieveDebugRequest, RetrieveDebugResponse } from '@/types/retrieve'

export async function retrieveDebug(
  payload: RetrieveDebugRequest,
): Promise<RetrieveDebugResponse> {
  const response = await http.post<RetrieveDebugResponse>('/api/hybrid_retrieve', payload)
  return response.data
}
