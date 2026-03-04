import { useState, useRef, useEffect } from 'react'
import type { Deal, Sentiment } from '../types'

const STAGE_COLORS: Record<string, string> = {
  prospecting: 'bg-slate-600',
  discovery: 'bg-blue-600',
  demo: 'bg-indigo-600',
  proposal: 'bg-amber-600',
  negotiation: 'bg-purple-600',
  closed_won: 'bg-emerald-600',
  closed_lost: 'bg-red-600',
}

function formatCurrency(amount: number | null, currency: string | null): string {
  if (amount == null || currency == null) return 'TBD'
  try {
    return new Intl.NumberFormat(undefined, {
      style: 'currency',
      currency: currency || 'USD',
    }).format(amount)
  } catch {
    return 'TBD'
  }
}

function sentimentDisplay(sentiment: Sentiment | null): { emoji: string; label: string } {
  if (!sentiment) return { emoji: '—', label: 'Unknown' }
  const map: Record<Sentiment, { emoji: string; label: string }> = {
    positive: { emoji: '🙂', label: 'Positive' },
    neutral: { emoji: '😐', label: 'Neutral' },
    negative: { emoji: '🙁', label: 'Negative' },
  }
  return map[sentiment]
}

function formatCreatedAt(createdAt: string): string {
  try {
    return new Date(createdAt).toLocaleDateString(undefined, {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  } catch {
    return createdAt
  }
}

function showCustomerIdBadge(customerId: string | null | undefined): boolean {
  if (customerId == null || customerId === '') return false
  const u = customerId.toUpperCase()
  if (u === '<UNKNOWN>' || u === 'UNKNOWN') return false
  return true
}

interface DealCardProps {
  deal: Deal
  onDelete: (id: number) => void
  onEdit: (deal: Deal) => void
}

export function DealCard({ deal, onDelete, onEdit }: DealCardProps) {
  const [menuOpen, setMenuOpen] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setMenuOpen(false)
      }
    }
    document.addEventListener('click', handleClickOutside)
    return () => document.removeEventListener('click', handleClickOutside)
  }, [])

  const stage = deal.deal_stage
  const stageClass = stage ? STAGE_COLORS[stage] ?? 'bg-slate-600' : 'bg-slate-600'
  const { emoji, label } = sentimentDisplay(deal.sentiment)

  return (
    <div className="bg-slate-800/80 rounded-xl p-4 border border-slate-700 flex flex-col gap-3">
      <div className="flex justify-between items-start">
        <div>
          <p className="font-medium text-slate-100">
            {deal.contact_name ?? '—'}
            {deal.contact_title && (
              <span className="text-slate-400 font-normal"> · {deal.contact_title}</span>
            )}
          </p>
          {deal.company_name && (
            <p className="text-sm text-slate-400">{deal.company_name}</p>
          )}
        </div>
        <div className="relative" ref={menuRef}>
          <button
            type="button"
            onClick={() => setMenuOpen((o) => !o)}
            className="p-1 rounded hover:bg-slate-600 text-slate-400"
            aria-label="Options"
            aria-expanded={menuOpen}
          >
            <span className="text-lg leading-none">⋮</span>
          </button>
          {menuOpen && (
            <div className="absolute right-0 mt-1 py-1 w-36 bg-slate-700 rounded-lg shadow-lg border border-slate-600 z-10">
              <button
                type="button"
                className="block w-full text-left px-3 py-2 text-sm text-slate-200 hover:bg-slate-600 rounded-t-lg"
                onClick={() => {
                  setMenuOpen(false)
                  onEdit(deal)
                }}
              >
                Edit
              </button>
              <button
                type="button"
                className="block w-full text-left px-3 py-2 text-sm text-red-300 hover:bg-slate-600 rounded-b-lg"
                onClick={() => {
                  setMenuOpen(false)
                  onDelete(deal.id)
                }}
              >
                Delete
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="flex flex-wrap gap-2 items-center">
        {stage && (
          <span className={`px-2 py-0.5 rounded text-xs font-medium text-white ${stageClass}`}>
            {stage.replace('_', ' ')}
          </span>
        )}
        <span className="text-slate-300 text-sm">
          {formatCurrency(deal.deal_amount, deal.currency)}
        </span>
        <span className="text-slate-400 text-sm">
          {emoji} {label}
        </span>
      </div>

      {deal.client_concerns.length > 0 && (
        <div>
          <p className="text-xs font-medium text-slate-500 uppercase tracking-wide mb-1">
            Pain Points
          </p>
          <ul className="text-sm text-slate-300 list-disc list-inside space-y-0.5">
            {deal.client_concerns.map((c, i) => (
              <li key={i}>{c}</li>
            ))}
          </ul>
        </div>
      )}

      {deal.action_items.length > 0 && (
        <div>
          <p className="text-xs font-medium text-slate-500 uppercase tracking-wide mb-1">
            Action Items
          </p>
          <ul className="text-sm text-slate-300 list-disc list-inside space-y-0.5">
            {deal.action_items.map((a, i) => (
              <li key={i}>{a}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-auto flex items-center justify-between text-xs text-slate-500">
        <span>{formatCreatedAt(deal.created_at)}</span>
        {showCustomerIdBadge(deal.customer_id) && (
          <span className="px-2 py-0.5 rounded bg-slate-700 text-slate-400">
            #{deal.customer_id}
          </span>
        )}
      </div>
    </div>
  )
}
