import { useState, useEffect } from 'react'
import type { Deal, DealStage, Sentiment } from '../types'

const STAGES: DealStage[] = [
  'prospecting',
  'discovery',
  'demo',
  'proposal',
  'negotiation',
  'closed_won',
  'closed_lost',
]
const SENTIMENTS: Sentiment[] = ['positive', 'neutral', 'negative']

interface EditDealFormProps {
  deal: Deal
  onSubmit: (payload: Partial<Deal>) => void
  onCancel: () => void
}

export function EditDealForm({ deal, onSubmit, onCancel }: EditDealFormProps) {
  const [contactName, setContactName] = useState(deal.contact_name ?? '')
  const [contactTitle, setContactTitle] = useState(deal.contact_title ?? '')
  const [companyName, setCompanyName] = useState(deal.company_name ?? '')
  const [dealStage, setDealStage] = useState<DealStage | ''>(deal.deal_stage ?? '')
  const [dealAmount, setDealAmount] = useState(
    deal.deal_amount != null ? String(deal.deal_amount) : ''
  )
  const [currency, setCurrency] = useState(deal.currency ?? '')
  const [clientConcerns, setClientConcerns] = useState(
    (deal.client_concerns ?? []).join('\n')
  )
  const [actionItems, setActionItems] = useState(
    (deal.action_items ?? []).join('\n')
  )
  const [sentiment, setSentiment] = useState<Sentiment | ''>(deal.sentiment ?? '')
  const [nextMeetingDate, setNextMeetingDate] = useState(
    deal.next_meeting_date ?? ''
  )

  useEffect(() => {
    setContactName(deal.contact_name ?? '')
    setContactTitle(deal.contact_title ?? '')
    setCompanyName(deal.company_name ?? '')
    setDealStage(deal.deal_stage ?? '')
    setDealAmount(deal.deal_amount != null ? String(deal.deal_amount) : '')
    setCurrency(deal.currency ?? '')
    setClientConcerns((deal.client_concerns ?? []).join('\n'))
    setActionItems((deal.action_items ?? []).join('\n'))
    setSentiment(deal.sentiment ?? '')
    setNextMeetingDate(deal.next_meeting_date ?? '')
  }, [deal])

  const handleSubmit = () => {
    const payload: Partial<Deal> = {
      contact_name: contactName || null,
      contact_title: contactTitle || null,
      company_name: companyName || null,
      deal_stage: dealStage || null,
      deal_amount: dealAmount ? parseFloat(dealAmount) : null,
      currency: currency || null,
      client_concerns: clientConcerns
        .split('\n')
        .map((s) => s.trim())
        .filter(Boolean),
      action_items: actionItems
        .split('\n')
        .map((s) => s.trim())
        .filter(Boolean),
      sentiment: sentiment || null,
      next_meeting_date: nextMeetingDate || null,
    }
    onSubmit(payload)
  }

  return (
    <div className="space-y-4 max-h-[60vh] overflow-y-auto">
      <div>
        <label className="block text-sm text-slate-400 mb-1">Contact name</label>
        <input
          type="text"
          value={contactName}
          onChange={(e) => setContactName(e.target.value)}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        />
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Title</label>
        <input
          type="text"
          value={contactTitle}
          onChange={(e) => setContactTitle(e.target.value)}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        />
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Company</label>
        <input
          type="text"
          value={companyName}
          onChange={(e) => setCompanyName(e.target.value)}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        />
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Stage</label>
        <select
          value={dealStage}
          onChange={(e) => setDealStage(e.target.value as DealStage | '')}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        >
          <option value="">—</option>
          {STAGES.map((s) => (
            <option key={s} value={s}>
              {s.replace('_', ' ')}
            </option>
          ))}
        </select>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <div>
          <label className="block text-sm text-slate-400 mb-1">Amount</label>
          <input
            type="number"
            step="any"
            value={dealAmount}
            onChange={(e) => setDealAmount(e.target.value)}
            className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
          />
        </div>
        <div>
          <label className="block text-sm text-slate-400 mb-1">Currency</label>
          <input
            type="text"
            value={currency}
            onChange={(e) => setCurrency(e.target.value)}
            placeholder="USD"
            className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
          />
        </div>
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Sentiment</label>
        <select
          value={sentiment}
          onChange={(e) => setSentiment(e.target.value as Sentiment | '')}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        >
          <option value="">—</option>
          {SENTIMENTS.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Next meeting (YYYY-MM-DD)</label>
        <input
          type="text"
          value={nextMeetingDate}
          onChange={(e) => setNextMeetingDate(e.target.value)}
          placeholder="2025-04-15"
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        />
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Pain points (one per line)</label>
        <textarea
          value={clientConcerns}
          onChange={(e) => setClientConcerns(e.target.value)}
          rows={3}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        />
      </div>
      <div>
        <label className="block text-sm text-slate-400 mb-1">Action items (one per line)</label>
        <textarea
          value={actionItems}
          onChange={(e) => setActionItems(e.target.value)}
          rows={3}
          className="w-full px-3 py-2 rounded bg-slate-700 text-slate-100 border border-slate-600"
        />
      </div>
      <div className="flex gap-3 pt-2">
        <button
          type="button"
          onClick={onCancel}
          className="px-4 py-2 rounded-lg bg-slate-600 hover:bg-slate-500"
        >
          Cancel
        </button>
        <button
          type="button"
          onClick={handleSubmit}
          className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500"
        >
          Save
        </button>
      </div>
    </div>
  )
}
