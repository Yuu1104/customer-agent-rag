import { http } from './http'

export async function uploadBatchCsv(file: File): Promise<Blob> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await http.post<Blob>('/api/batch', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    responseType: 'blob',
    timeout: 300000,
  })

  return response.data
}
