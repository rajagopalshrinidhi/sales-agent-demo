import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from '../App'
import * as api from '../api'

vi.mock('../api', () => ({
  fetchDeals: vi.fn(),
  analyzeTranscript: vi.fn(),
  deleteDeal: vi.fn(),
  updateDeal: vi.fn(),
}))

describe('App', () => {
  beforeEach(() => {
    vi.mocked(api.fetchDeals).mockResolvedValue([])
  })

  it('loads deals on mount and shows empty state', async () => {
    render(<App />)
    expect(api.fetchDeals).toHaveBeenCalled()
    expect(screen.getAllByText(/No deals yet/).length).toBeGreaterThan(0)
  })

  it('shows deal cards when deals loaded', async () => {
    vi.mocked(api.fetchDeals).mockResolvedValue([
      {
        id: 1,
        contact_name: 'Alice',
        contact_title: 'CTO',
        company_name: 'Corp',
        deal_stage: 'discovery',
        deal_amount: 10000,
        currency: 'USD',
        client_concerns: [],
        action_items: [],
        sentiment: 'positive',
        next_meeting_date: null,
        created_at: '2025-03-01T12:00:00',
        customer_id: null,
      } as Awaited<ReturnType<typeof api.fetchDeals>>[number],
    ])
    render(<App />)
    await screen.findByText('Alice')
    expect(screen.getByText('Corp')).toBeInTheDocument()
  })

  it('analyze button calls api and prepends deal', async () => {
    const user = userEvent.setup()
    const newDeal = {
      id: 2,
      contact_name: 'Bob',
      company_name: 'Inc',
      deal_stage: 'demo',
      deal_amount: null,
      currency: null,
      client_concerns: [],
      action_items: [],
      sentiment: null,
      next_meeting_date: null,
      created_at: '2025-03-02T12:00:00',
      customer_id: null,
      contact_title: null,
    } as Awaited<ReturnType<typeof api.analyzeTranscript>>
    vi.mocked(api.analyzeTranscript).mockResolvedValue(newDeal)
    render(<App />)
    const textarea = screen.getAllByPlaceholderText(/paste your sales call/i)[0]
    await user.type(textarea, 'Call transcript here')
    await user.click(screen.getAllByRole('button', { name: /analyze transcript/i })[0])
    expect(api.analyzeTranscript).toHaveBeenCalledWith('Call transcript here')
    await screen.findByText('Bob')
  })

  it('delete confirm modal and delete flow', async () => {
    const user = userEvent.setup()
    vi.mocked(api.fetchDeals).mockResolvedValue([
      {
        id: 1,
        contact_name: 'Jane',
        company_name: 'X',
        deal_stage: 'prospecting',
        deal_amount: null,
        currency: null,
        client_concerns: [],
        action_items: [],
        sentiment: null,
        next_meeting_date: null,
        created_at: '2025-03-01',
        customer_id: null,
        contact_title: null,
      } as Awaited<ReturnType<typeof api.fetchDeals>>[number],
    ])
    vi.mocked(api.deleteDeal).mockResolvedValue()
    render(<App />)
    await screen.findByText('Jane')
    const menuBtns = screen.getAllByLabelText('Options')
    await user.click(menuBtns[0])
    const deleteBtns = screen.getAllByText('Delete')
    await user.click(deleteBtns[0])
    expect(screen.getByText(/are you sure you want to delete/i)).toBeInTheDocument()
    await user.click(screen.getByText(/yes, delete/i))
    expect(api.deleteDeal).toHaveBeenCalled()
    expect(api.deleteDeal).toHaveBeenCalledWith(
      expect.any(Number)
    )
  })
})
