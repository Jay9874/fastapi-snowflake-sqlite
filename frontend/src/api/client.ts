import type {
  DbHealthResponse,
  HealthResponse,
  Item,
  ItemCreate,
  ItemUpdate,
} from '../types/api'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? '/api/v1'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
    ...init,
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const data = (await response.json()) as { detail?: string }
      if (data.detail) {
        message = data.detail
      }
    } catch {
      // ignore non-JSON error bodies
    }
    throw new Error(message)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

export const api = {
  health: () => request<HealthResponse>('/health'),
  dbHealth: () => request<DbHealthResponse>('/health/db'),
  listItems: (offset = 0, limit = 50) =>
    request<Item[]>(`/items?offset=${offset}&limit=${limit}`),
  getItem: (id: number) => request<Item>(`/items/${id}`),
  createItem: (payload: ItemCreate) =>
    request<Item>('/items', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  updateItem: (id: number, payload: ItemUpdate) =>
    request<Item>(`/items/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),
  deleteItem: (id: number) =>
    request<void>(`/items/${id}`, {
      method: 'DELETE',
    }),
}
