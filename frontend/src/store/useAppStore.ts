import { create } from 'zustand'

import { api } from '../api/client'
import type {
  DbHealthResponse,
  HealthResponse,
  Item,
  ItemCreate,
  ItemUpdate,
} from '../types/api'

interface AppState {
  health: HealthResponse | null
  dbHealth: DbHealthResponse | null
  items: Item[]
  loadingHealth: boolean
  loadingItems: boolean
  submitting: boolean
  error: string | null
  clearError: () => void
  fetchHealth: () => Promise<void>
  fetchItems: () => Promise<void>
  createItem: (payload: ItemCreate) => Promise<Item | null>
  updateItem: (id: number, payload: ItemUpdate) => Promise<Item | null>
  deleteItem: (id: number) => Promise<boolean>
}

export const useAppStore = create<AppState>((set) => ({
  health: null,
  dbHealth: null,
  items: [],
  loadingHealth: false,
  loadingItems: false,
  submitting: false,
  error: null,

  clearError: () => set({ error: null }),

  fetchHealth: async () => {
    set({ loadingHealth: true, error: null })
    try {
      const [health, dbHealth] = await Promise.all([api.health(), api.dbHealth()])
      set({ health, dbHealth, loadingHealth: false })
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load health status'
      set({ error: message, loadingHealth: false, dbHealth: null })
    }
  },

  fetchItems: async () => {
    set({ loadingItems: true, error: null })
    try {
      const items = await api.listItems()
      set({ items, loadingItems: false })
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load items'
      set({ error: message, loadingItems: false })
    }
  },

  createItem: async (payload) => {
    set({ submitting: true, error: null })
    try {
      const created = await api.createItem(payload)
      set((state) => ({ items: [...state.items, created], submitting: false }))
      return created
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to create item'
      set({ error: message, submitting: false })
      return null
    }
  },

  updateItem: async (id, payload) => {
    set({ submitting: true, error: null })
    try {
      const updated = await api.updateItem(id, payload)
      set((state) => ({
        items: state.items.map((item) => (item.id === id ? updated : item)),
        submitting: false,
      }))
      return updated
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to update item'
      set({ error: message, submitting: false })
      return null
    }
  },

  deleteItem: async (id) => {
    set({ submitting: true, error: null })
    try {
      await api.deleteItem(id)
      set((state) => ({
        items: state.items.filter((item) => item.id !== id),
        submitting: false,
      }))
      return true
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to delete item'
      set({ error: message, submitting: false })
      return false
    }
  },
}))
