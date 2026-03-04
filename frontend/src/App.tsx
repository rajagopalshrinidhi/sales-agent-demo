import { useState, useEffect, useCallback } from 'react'
import { ToastProvider, useToast } from './contexts/ToastContext'
import { ToastContainer } from './components/Toast'
import { Modal } from './components/Modal'
import { DealCard } from './components/DealCard'
import { EditDealForm } from './components/EditDealForm'
import { fetchDeals, analyzeTranscript, deleteDeal, updateDeal } from './api'
import type { Deal } from './types'

// #region agent log
function debugLog(location: string, message: string, data: Record<string, unknown>, hypothesisId: string, runId: string) {
  fetch('http://127.0.0.1:7270/ingest/8483fad9-5939-4d7d-a27e-37dc117e2563', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Debug-Session-Id': 'b981b9' },
    body: JSON.stringify({
      sessionId: 'b981b9',
      location,
      message,
      data,
      hypothesisId,
      runId,
      timestamp: Date.now(),
    }),
  }).catch(() => {})
}
// #endregion

function AppContent() {
  const [deals, setDeals] = useState<Deal[]>([])
  const [transcript, setTranscript] = useState('')
  const [loading, setLoading] = useState(false)
  const [deleteConfirmId, setDeleteConfirmId] = useState<number | null>(null)
  const [editDeal, setEditDeal] = useState<Deal | null>(null)
  const [duplicateConfirm, setDuplicateConfirm] = useState<{
    transcript: string
    existingDeal: Deal
  } | null>(null)
  const { addToast } = useToast()

  const loadDeals = useCallback(async () => {
    try {
      const data = await fetchDeals()
      setDeals(data)
    } catch (e) {
      addToast({ type: 'error', message: e instanceof Error ? e.message : 'Failed to load deals' })
    }
  }, [addToast])

  useEffect(() => {
    loadDeals()
  }, [loadDeals])

  const handleAnalyze = async () => {
    const text = transcript.trim()
    if (!text) {
      addToast({ type: 'error', message: 'Please paste a transcript first.' })
      return
    }
    const normalized = text.replace(/\r\n/g, '\n').trim()
    const existing = deals.find((d) => {
      if (typeof d.transcript !== 'string') return false
      return d.transcript.replace(/\r\n/g, '\n').trim() === normalized
    })
    if (existing) {
      // #region agent log
      debugLog(
        'frontend/src/App.tsx:handleAnalyze',
        'Duplicate transcript detected before API call',
        { existingId: existing.id, rawLen: transcript.length, trimmedLen: text.length },
        'H3',
        'pre'
      )
      // #endregion
      setDuplicateConfirm({ transcript: text, existingDeal: existing })
      return
    }
    // #region agent log
    debugLog(
      'frontend/src/App.tsx:handleAnalyze',
      'Analyze started (client transcript stats)',
      {
        rawLen: transcript.length,
        trimmedLen: text.length,
        rawHasLeadingWs: /^\s/.test(transcript),
        rawHasTrailingWs: /\s$/.test(transcript),
      },
      'H3',
      'pre'
    )
    // #endregion
    await runAnalyze(text)
  }

  const runAnalyze = async (text: string) => {
    setLoading(true)
    try {
      const newDeal = await analyzeTranscript(text)
      setDeals((prev) => {
        // #region agent log
        const idAlreadyPresent = prev.some((d) => d.id === newDeal.id)
        const fingerprintAlreadyPresent =
          typeof newDeal.fingerprint === 'string' && newDeal.fingerprint.length > 0
            ? prev.some((d) => d.fingerprint === newDeal.fingerprint)
            : false
        debugLog(
          'frontend/src/App.tsx:handleAnalyze',
          'Analyze returned deal (dedupe check)',
          {
            newDealId: newDeal.id,
            fingerprint: newDeal.fingerprint,
            prevLen: prev.length,
            idAlreadyPresent,
            fingerprintAlreadyPresent,
          },
          'H4',
          'post'
        )
        // #endregion
        if (idAlreadyPresent || fingerprintAlreadyPresent) {
          addToast({
            type: 'info',
            message: 'A similar deal already exists. Updated the existing card.',
          })
          const filtered = prev.filter((d) => d.id !== newDeal.id)
          return [newDeal, ...filtered]
        }
        return [newDeal, ...prev]
      })
      setTranscript('')
      addToast({ type: 'success', message: 'Deal analyzed and saved.' })
    } catch (e) {
      addToast({
        type: 'error',
        message: e instanceof Error ? e.message : 'Analysis failed.',
      })
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteClick = (id: number) => {
    setDeleteConfirmId(id)
  }

  const handleDeleteConfirm = async () => {
    if (deleteConfirmId == null) return
    try {
      await deleteDeal(deleteConfirmId)
      setDeals((prev) => prev.filter((d) => d.id !== deleteConfirmId))
      addToast({ type: 'success', message: 'Deal deleted.' })
    } catch (e) {
      addToast({ type: 'error', message: e instanceof Error ? e.message : 'Delete failed.' })
    } finally {
      setDeleteConfirmId(null)
    }
  }

  const handleEditClick = (deal: Deal) => {
    setEditDeal(deal)
  }

  const handleEditSubmit = async (payload: Partial<Deal>) => {
    if (editDeal == null) return
    try {
      const updated = await updateDeal(editDeal.id, payload)
      setDeals((prev) =>
        prev.map((d) => (d.id === updated.id ? updated : d))
      )
      addToast({ type: 'success', message: 'Deal updated.' })
      setEditDeal(null)
    } catch (e) {
      addToast({ type: 'error', message: e instanceof Error ? e.message : 'Update failed.' })
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="max-w-7xl mx-auto p-6">
        <h1 className="text-2xl font-bold mb-6">Sales Agent Demo</h1>
        <div className="grid grid-cols-1 lg:grid-cols-[minmax(0,0.4fr)_minmax(0,0.6fr)] gap-6">
          <div className="flex flex-col gap-4">
            <label className="text-sm text-slate-400">Paste transcript</label>
            <textarea
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Paste your sales call transcript here..."
              className="min-h-[200px] w-full px-4 py-3 rounded-lg bg-slate-800 border border-slate-600 text-slate-100 placeholder-slate-500 resize-y"
              disabled={loading}
            />
            <button
              type="button"
              onClick={handleAnalyze}
              disabled={loading}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Analyzing…' : 'Analyze Transcript'}
            </button>
          </div>
          <div>
            <h2 className="text-lg font-semibold mb-4">Deals</h2>
            {deals.length === 0 ? (
              <p className="text-slate-500">No deals yet. Analyze a transcript to create one.</p>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                {deals.map((deal) => (
                  <DealCard
                    key={deal.id}
                    deal={deal}
                    onDelete={handleDeleteClick}
                    onEdit={handleEditClick}
                  />
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {deleteConfirmId != null && (
        <Modal
          title="Delete deal?"
          onCancel={() => setDeleteConfirmId(null)}
          onConfirm={handleDeleteConfirm}
          confirmLabel="Yes, delete"
        >
          <p className="text-slate-300">Are you sure you want to delete this deal?</p>
        </Modal>
      )}

      {editDeal != null && (
        <Modal
          title="Edit deal"
          onCancel={() => setEditDeal(null)}
          showConfirm={false}
        >
          <EditDealForm
            deal={editDeal}
            onSubmit={handleEditSubmit}
            onCancel={() => setEditDeal(null)}
          />
        </Modal>
      )}

      {duplicateConfirm != null && (
        <Modal
          title="Similar deal already exists"
          onCancel={() => {
            addToast({ type: 'info', message: 'Canceled. Existing deal kept.' })
            setDuplicateConfirm(null)
          }}
          onConfirm={async () => {
            const t = duplicateConfirm.transcript
            setDuplicateConfirm(null)
            await runAnalyze(t)
          }}
          confirmLabel="Re-analyze anyway"
        >
          <p className="text-slate-300">
            A deal with the same transcript already exists (ID {duplicateConfirm.existingDeal.id}). Do you want to
            re-analyze and update it anyway?
          </p>
        </Modal>
      )}

      <ToastContainer />
    </div>
  )
}

export default function App() {
  return (
    <ToastProvider>
      <AppContent />
    </ToastProvider>
  )
}
