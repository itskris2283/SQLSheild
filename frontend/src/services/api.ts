const API_BASE = '/api/v1'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export interface QueryRequest {
  question: string
}

export interface QueryResult {
  sql: string
  safe: boolean
  risk_level: string
  cost: Record<string, unknown>
  explanation: string
  guardrail_details: Record<string, unknown>
  results: {
    columns: string[]
    rows: Record<string, unknown>[]
    row_count: number
    total_available: number
    error: string | null
  }
  execution_time: number
}

export interface ValidateResult {
  sql: string
  valid: boolean
  message: string
  risk_level: string
  guardrail_details: Record<string, unknown>
  cost: Record<string, unknown>
}

export interface HistoryItem {
  id: number
  question: string
  sql_query: string
  execution_time: number | null
  cost: string | null
  result_count: number | null
  safe: boolean | null
  risk_level: string | null
  explanation: string | null
  error: string | null
  created_at: string | null
}

export interface AnalyticsData {
  overview: {
    total_queries: number
    avg_execution_time: number
    blocked_queries: number
    failed_queries: number
  }
  top_tables: { table_name: string; query_count: number }[]
  daily_activity: { date: string; query_count: number; avg_time: number }[]
  cost_distribution: { cost: string; count: number }[]
  metrics?: Record<string, unknown>
}

export interface SecurityData {
  logs: {
    id: number
    question: string
    sql_query: string
    reason: string
    risk_level: string
    created_at: string | null
  }[]
  summary: {
    total_threats: number
    unique_threat_types: number
    unique_attempts: number
  }
  threats_by_type: { reason: string; count: number }[]
}

export interface SchemaTable {
  table_name: string
  columns: { name: string; type: string; nullable: boolean; is_primary_key: boolean }[]
  row_count: number
  size: string | null
}

export const api = {
  query: (data: QueryRequest) =>
    request<QueryResult>('/query', { method: 'POST', body: JSON.stringify(data) }),

  validate: (sql: string) =>
    request<ValidateResult>('/validate', { method: 'POST', body: JSON.stringify({ sql }) }),

  explain: (sql: string, question: string) =>
    request<{ sql: string; explanation: string; question: string }>('/explain', {
      method: 'POST',
      body: JSON.stringify({ sql, question }),
    }),

  getHistory: (limit = 100, offset = 0) =>
    request<{ items: HistoryItem[]; total: number }>(`/history?limit=${limit}&offset=${offset}`),

  getAnalytics: () => request<AnalyticsData>('/analytics'),

  getSecurity: () => request<SecurityData>('/security'),

  getSchema: () => request<{ schema: SchemaTable[] }>('/schema'),

  health: () => request<{ status: string; version: string }>('/health'),
}
