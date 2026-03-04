import type { Deal } from './types'

const API_BASE = 'http://localhost:8000'

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const message = (body as { detail?: string }).detail ?? res.statusText
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message))
  }
  if (res.status === 204) return undefined as T
  return res.json()
}

export async function fetchDeals(): Promise<Deal[]> {
  const res = await fetch(`${API_BASE}/deals`)
  return handleResponse<Deal[]>(res)
}

export async function analyzeTranscript(transcript: string): Promise<Deal> {
  const res = await fetch(`${API_BASE}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ transcript }),
  })
  return handleResponse<Deal>(res)
}

export async function deleteDeal(id: number): Promise<void> {
  const res = await fetch(`${API_BASE}/deals/${id}`, { method: 'DELETE' })
  await handleResponse<void>(res)
}

export async function updateDeal(id: number, payload: Partial<Deal>): Promise<Deal> {
  const res = await fetch(`${API_BASE}/deals/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return handleResponse<Deal>(res)
}
