import { type FormEvent, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { api } from '../api/client'
import { useAppStore } from '../store/useAppStore'
import type { Item } from '../types/api'

export function ItemDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { updateItem, deleteItem, submitting } = useAppStore()

  const itemId = Number(id)
  const isValidId = Number.isFinite(itemId)

  const [item, setItem] = useState<Item | null>(null)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [price, setPrice] = useState('0')
  const [isActive, setIsActive] = useState(true)
  const [loading, setLoading] = useState(isValidId)
  const [loadError, setLoadError] = useState<string | null>(
    isValidId ? null : 'Invalid item ID',
  )

  useEffect(() => {
    if (!isValidId) {
      return
    }

    let cancelled = false
    api
      .getItem(itemId)
      .then((data) => {
        if (cancelled) return
        setItem(data)
        setName(data.name)
        setDescription(data.description ?? '')
        setPrice(String(data.price))
        setIsActive(data.is_active)
        setLoading(false)
      })
      .catch((err) => {
        if (cancelled) return
        setLoadError(err instanceof Error ? err.message : 'Failed to load item')
        setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [isValidId, itemId])

  const handleSave = async (e: FormEvent) => {
    e.preventDefault()
    if (!item) return

    const updated = await updateItem(item.id, {
      name: name.trim(),
      description: description.trim() || null,
      price: Number(price) || 0,
      is_active: isActive,
    })

    if (updated) {
      setItem(updated)
      navigate('/')
    }
  }

  const handleDelete = async () => {
    if (!item) return
    const ok = await deleteItem(item.id)
    if (ok) navigate('/')
  }

  if (loading) {
    return <p className="text-sm text-slate-500">Loading item...</p>
  }

  if (loadError || !item) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <p className="text-sm text-rose-600">{loadError ?? 'Item not found'}</p>
        <Link to="/" className="mt-3 inline-block text-sm font-medium text-slate-700 underline">
          Back to Items
        </Link>
      </div>
    )
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
      <div className="flex items-center justify-between border-b border-slate-200 pb-4">
        <div>
          <Link to="/" className="text-xs font-medium text-slate-500 hover:text-slate-900">
            ← Back to Items
          </Link>
          <h1 className="mt-1 text-lg font-semibold text-slate-900">Edit Item #{item.id}</h1>
        </div>
        <button
          type="button"
          disabled={submitting}
          onClick={() => void handleDelete()}
          className="rounded-lg border border-rose-200 px-3 py-1.5 text-xs font-medium text-rose-700 hover:bg-rose-50 disabled:opacity-50"
        >
          Delete
        </button>
      </div>

      <form onSubmit={handleSave} className="mt-5 space-y-4">
        <div>
          <label className="block text-xs font-medium text-slate-600">Name</label>
          <input
            type="text"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-slate-900 focus:outline-none"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-xs font-medium text-slate-600">Price</label>
            <input
              type="number"
              min="0"
              step="0.01"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-slate-900 focus:outline-none"
            />
          </div>

          <div className="flex items-end pb-2">
            <label className="inline-flex items-center gap-2 text-sm text-slate-700">
              <input
                type="checkbox"
                checked={isActive}
                onChange={(e) => setIsActive(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300"
              />
              Active
            </label>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600">Description</label>
          <textarea
            rows={3}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-slate-900 focus:outline-none"
          />
        </div>

        <div className="flex items-center justify-between pt-2 text-xs text-slate-500">
          <span>Created: {new Date(item.created_at).toLocaleString()}</span>
          <button
            type="submit"
            disabled={submitting}
            className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
          >
            {submitting ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  )
}
