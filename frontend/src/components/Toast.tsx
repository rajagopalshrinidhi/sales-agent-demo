import { useToast } from '../contexts/ToastContext'

const styles: Record<string, string> = {
  success: 'bg-emerald-800/90 text-emerald-100 border-emerald-600',
  error: 'bg-red-900/90 text-red-100 border-red-600',
  info: 'bg-sky-900/90 text-sky-100 border-sky-600',
}

export function ToastContainer() {
  const { toasts } = useToast()
  return (
    <div
      className="fixed top-4 right-4 z-50 flex flex-col gap-2 max-w-sm"
      aria-live="polite"
    >
      {toasts.map((t) => (
        <div
          key={t.id}
          className={`px-4 py-3 rounded-lg border shadow-lg ${styles[t.type] ?? styles.info}`}
          role="alert"
        >
          {t.message}
        </div>
      ))}
    </div>
  )
}
