import { describe, it, expect, vi, beforeEach } from 'vitest'
import { fetchDeals, analyzeTranscript, deleteDeal, updateDeal } from '../api'

const BASE = 'http://localhost:8000'

describe('api', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })

  it('fetchDeals returns deals', async () => {
    const deals = [{ id: 1, contact_name: 'Jane', created_at: '2025-01-01' }]
    ;(fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(deals),
    })
    const result = await fetchDeals()
    expect(fetch).toHaveBeenCalledWith(`${BASE}/deals`)
    expect(result).toEqual(deals)
  })

  it('fetchDeals throws on error', async () => {
    ;(fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: false,
      statusText: 'Server Error',
      json: () => Promise.resolve({}),
    })
    await expect(fetchDeals()).rejects.toThrow('Server Error')
  })

  it('analyzeTranscript sends POST and returns deal', async () => {
    const deal = { id: 1, contact_name: 'Bob', created_at: '2025-01-01' }
    ;(fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(deal),
    })
    const result = await analyzeTranscript('Hello world')
    expect(fetch).toHaveBeenCalledWith(`${BASE}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ transcript: 'Hello world' }),
    })
    expect(result).toEqual(deal)
  })

  it('deleteDeal sends DELETE', async () => {
    ;(fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({ ok: true, status: 204 })
    await deleteDeal(1)
    expect(fetch).toHaveBeenCalledWith(`${BASE}/deals/1`, { method: 'DELETE' })
  })

  it('updateDeal sends PUT with payload', async () => {
    const updated = { id: 1, contact_name: 'Updated', created_at: '2025-01-01' }
    ;(fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(updated),
    })
    const result = await updateDeal(1, { contact_name: 'Updated' })
    expect(fetch).toHaveBeenCalledWith(`${BASE}/deals/1`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ contact_name: 'Updated' }),
    })
    expect(result).toEqual(updated)
  })
})
