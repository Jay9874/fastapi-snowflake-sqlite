export interface Item {
  id: number
  name: string
  description: string | null
  price: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ItemCreate {
  name: string
  description?: string | null
  price: number
  is_active: boolean
}

export interface ItemUpdate {
  name?: string
  description?: string | null
  price?: number
  is_active?: boolean
}

export interface HealthResponse {
  status: string
  environment: string
  backend: string
}

export interface DbHealthResponse {
  status: string
  backend: string
  dialect: string
}
