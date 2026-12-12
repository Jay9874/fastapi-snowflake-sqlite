import { useEffect } from 'react'
import { NavLink, Outlet } from 'react-router-dom'

import { useAppStore } from '../store/useAppStore'

export function Layout() {
  const { health, dbHealth, error, clearError, fetchHealth } = useAppStore()

  useEffect(() => {
    void fetchHealth()
  }, [fetchHealth])

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `rounded-lg px-3 py-1.5 text-sm font-medium transition ${
      isActive
        ? 'bg-slate-900 text-white'
        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
    }`

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3 sm:px-6">
          <div className="flex items-center gap-6">
            <span className="text-base font-semibold tracking-tight text-slate-900">
              FastAPI Tester
            </span>
            <nav className="flex items-center gap-1">
              <NavLink to="/" end className={navLinkClass}>
                Items
              </NavLink>
              <NavLink to="/health" className={navLinkClass}>
                Health
              </NavLink>
            </nav>
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 font-medium ${
                dbHealth?.status === 'ok'
                  ? 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200'
                  : 'bg-amber-50 text-amber-700 ring-1 ring-amber-200'
              }`}
            >
              <span
                className={`h-2 w-2 rounded-full ${
                  dbHealth?.status === 'ok' ? 'bg-emerald-500' : 'bg-amber-500'
                }`}
              />
              {health?.backend ? `Backend: ${health.backend}` : 'Checking API...'}
            </span>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-6 sm:px-6">
        {error && (
          <div className="mb-4 flex items-center justify-between rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
            <span>{error}</span>
            <button
              type="button"
              onClick={clearError}
              className="ml-4 font-medium text-rose-600 hover:text-rose-900"
            >
              Dismiss
            </button>
          </div>
        )}
        <Outlet />
      </main>
    </div>
  )
}
