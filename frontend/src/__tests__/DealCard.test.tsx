import { describe, it, expect, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { DealCard } from '../components/DealCard'
import type { Deal } from '../types'

const baseDeal: Deal = {
  id: 1,
  customer_id: 'cust-1',
  contact_name: 'Jane Doe',
  contact_title: 'VP Eng',
  company_name: 'Acme',
  deal_stage: 'proposal',
  deal_amount: 50000,
  currency: 'USD',
  client_concerns: ['Budget'],
  action_items: ['Send proposal'],
  sentiment: 'positive',
  next_meeting_date: '2025-04-15',
  created_at: '2025-03-01T12:00:00',
}

describe('DealCard', () => {
  it('renders contact, company, stage, value, sentiment', () => {
    const onDelete = vi.fn()
    const onEdit = vi.fn()
    render(<DealCard deal={baseDeal} onDelete={onDelete} onEdit={onEdit} />)
    expect(screen.getByText('Jane Doe')).toBeInTheDocument()
    expect(screen.getByText('Acme')).toBeInTheDocument()
    expect(screen.getByText('proposal')).toBeInTheDocument()
    expect(screen.getByText(/50,000/)).toBeInTheDocument()
    expect(screen.getByText(/Positive/)).toBeInTheDocument()
    expect(screen.getByText('Pain Points')).toBeInTheDocument()
    expect(screen.getByText('Action Items')).toBeInTheDocument()
    expect(screen.getByText('#cust-1')).toBeInTheDocument()
  })

  it('hides customer_id badge when UNKNOWN', () => {
    const onDelete = vi.fn()
    const onEdit = vi.fn()
    render(
      <DealCard deal={{ ...baseDeal, customer_id: '<UNKNOWN>' }} onDelete={onDelete} onEdit={onEdit} />
    )
    expect(screen.queryByText('#<UNKNOWN>')).not.toBeInTheDocument()
  })

  it('shows TBD when amount or currency missing', () => {
    const onDelete = vi.fn()
    const onEdit = vi.fn()
    render(
      <DealCard
        deal={{ ...baseDeal, deal_amount: null, currency: null }}
        onDelete={onDelete}
        onEdit={onEdit}
      />
    )
    expect(screen.getByText('TBD')).toBeInTheDocument()
  })

  it('opens menu and calls onEdit when Edit clicked', async () => {
    const user = userEvent.setup()
    const onDelete = vi.fn()
    const onEdit = vi.fn()
    const { container } = render(<DealCard deal={baseDeal} onDelete={onDelete} onEdit={onEdit} />)
    const card = container.firstChild as HTMLElement
    await user.click(within(card).getByLabelText('Options'))
    await user.click(within(card).getByText('Edit'))
    expect(onEdit).toHaveBeenCalledWith(baseDeal)
  })

  it('opens menu and calls onDelete when Delete clicked', async () => {
    const user = userEvent.setup()
    const onDelete = vi.fn()
    const onEdit = vi.fn()
    const { container } = render(<DealCard deal={baseDeal} onDelete={onDelete} onEdit={onEdit} />)
    const card = container.firstChild as HTMLElement
    await user.click(within(card).getByLabelText('Options'))
    await user.click(within(card).getByText('Delete'))
    expect(onDelete).toHaveBeenCalledWith(1)
  })
})
