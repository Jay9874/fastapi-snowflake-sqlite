import { type FormEvent, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { useAppStore } from '../store/useAppStore'

export function ItemsPage() {
  const { items, loadingItems, submitting, fetchItems, createItem, updateItem, deleteItem } =
    useAppStore()

  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [price, setPrice] = useState('0')
  const [isActive, setIsActive] = useState(true)

  useEffect(() => {
    void fetchItems()
  }, [fetchItems])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!name.trim()) return

    const created = await createItem({
      name: name.trim(),
      description: description.trim() || null,
      price: Number(price) || 0,
      is_active: isActive,
    })

    if (created) {
      setName('')
      setDescription('')
      setPrice('0')
      setIsActive(true)
    }
  }

  return (
    <div className="space-y-6">
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        <h1 className="text-lg font-semibold text-slate-900">Create Item</h1>
        <form onSubmit={handleSubmit} className="mt-4 grid gap-4 sm:grid-cols-4">
          <div className="sm:col-span-1">
            <label className="block text-xs font-medium text-slate-600">Name</label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Widget"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-slate-900 focus:outline-none"
            />
          </div>

          <div className="sm:col-span-1">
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

          <div className="sm:col-span-2">
            <label className="block text-xs font-medium text-slate-600">Description</label>
            <input
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Optional description"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-slate-900 focus:outline-none"
            />
          </div>

          <div className="flex items-center justify-between sm:col-span-4">
            <label className="inline-flex items-center gap-2 text-sm text-slate-700">
              <input
                type="checkbox"
                checked={isActive}
                onChange={(e) => setIsActive(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300"
              />
              Active
            </label>

            <button
              type="submit"
              disabled={submitting}
              className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800 disabled:opacity-50"
            >
              {submitting ? 'Saving...' : 'Add Item'}
            </button>
          </div>
        </form>
      </section>

      <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3">
          <h2 className="text-base font-semibold text-slate-900">Items ({items.length})</h2>
          <button
            type="button"
            onClick={() => void fetchItems()}
            disabled={loadingItems}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            {loadingItems ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>

        {loadingItems && items.length === 0 ? (
          <p className="p-6 text-center text-sm text-slate-500">Loading items...</p>
        ) : items.length === 0 ? (
          <p className="p-6 text-center text-sm text-slate-500">
            No items yet. Add one above to test the API.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3">ID</th>
                  <th className="px-5 py-3">Name</th>
                  <th className="px-5 py-3">Description</th>
                  <th className="px-5 py-3">Price</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50">
                    <td className="px-5 py-3 font-mono text-xs text-slate-500">{item.id}</td>
                    <td className="px-5 py-3 font-medium text-slate-900">
                      <Link to={`/items/${item.id}`} className="hover:underline">
                        {item.name}
                      </Link>
                    </td>
                    <td className="px-5 py-3 text-slate-600">{item.description ?? '—'}</td>
                    <td className="px-5 py-3 font-mono">${item.price.toFixed(2)}</td>
                    <td className="px-5 py-3">
                      <button
                        type="button"
                        disabled={submitting}
                        onClick={() => void updateItem(item.id, { is_active: !item.is_active })}
                        className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
                          item.is_active
                            ? 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200'
                            : 'bg-slate-100 text-slate-600 ring-1 ring-slate-200'
                        }`}
                      >
                        {item.is_active ? 'Active' : 'Inactive'}
                      </button>
                    </td>
                    <td className="px-5 py-3 text-right space-x-3">
                      <Link
                        to={`/items/${item.id}`}
                        className="text-xs font-medium text-slate-600 hover:text-slate-900"
                      >
                        Edit
                      </Link>
                      <button
                        type="button"
                        disabled={submitting}
                        onClick={() => void deleteItem(item.id)}
                        className="text-xs font-medium text-rose-600 hover:text-rose-800 disabled:opacity-50"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
