import { useAppStore } from '../store/useAppStore'

export function HealthPage() {
  const { health, dbHealth, loadingHealth, fetchHealth } = useAppStore()

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-semibold text-slate-900">API & Database Health</h1>
        <button
          type="button"
          onClick={() => void fetchHealth()}
          disabled={loadingHealth}
          className="rounded-lg bg-slate-900 px-3.5 py-2 text-xs font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        >
          {loadingHealth ? 'Checking...' : 'Re-check'}
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900">Liveness (/api/v1/health)</h2>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-500">Status</dt>
              <dd className="font-mono">{health?.status ?? '—'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Environment</dt>
              <dd className="font-mono">{health?.environment ?? '—'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Backend</dt>
              <dd className="font-mono">{health?.backend ?? '—'}</dd>
            </div>
          </dl>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900">
            DB Readiness (/api/v1/health/db)
          </h2>
          <dl className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-500">Status</dt>
              <dd className="font-mono">{dbHealth?.status ?? 'unavailable'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Backend</dt>
              <dd className="font-mono">{dbHealth?.backend ?? '—'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Dialect</dt>
              <dd className="font-mono">{dbHealth?.dialect ?? '—'}</dd>
            </div>
          </dl>
        </div>
      </div>
    </div>
  )
}
