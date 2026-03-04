import type { ReactNode } from 'react'

interface ModalProps {
  title: string
  children: ReactNode
  onConfirm?: () => void
  onCancel: () => void
  confirmLabel?: string
  cancelLabel?: string
  showConfirm?: boolean
}

export function Modal({
  title,
  children,
  onConfirm,
  onCancel,
  confirmLabel = 'Confirm',
  cancelLabel = 'Cancel',
  showConfirm = true,
}: ModalProps) {
  return (
    <div
      className="fixed inset-0 z-40 flex items-center justify-center bg-black/60"
      onClick={onCancel}
      role="dialog"
      aria-modal="true"
      aria-labelledby="modal-title"
    >
      <div
        className="bg-slate-800 text-slate-100 rounded-xl shadow-xl max-w-lg w-full mx-4 p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 id="modal-title" className="text-lg font-semibold mb-4">
          {title}
        </h2>
        <div className="mb-6">{children}</div>
        <div className="flex justify-end gap-3">
          <button
            type="button"
            onClick={onCancel}
            className="px-4 py-2 rounded-lg bg-slate-600 hover:bg-slate-500"
          >
            {cancelLabel}
          </button>
          {showConfirm && onConfirm && (
            <button
              type="button"
              onClick={onConfirm}
              className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500"
            >
              {confirmLabel}
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
