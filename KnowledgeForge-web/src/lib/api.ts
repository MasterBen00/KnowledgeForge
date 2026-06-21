const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1'

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message)
  }
}

function csrfToken() {
  return document.cookie
    .split('; ')
    .find((item) => item.startsWith('kf_csrf='))
    ?.split('=')[1]
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  if (!(options.body instanceof FormData)) {
    headers.set('content-type', 'application/json')
  }
  const csrf = csrfToken()
  if (csrf) headers.set('x-csrf-token', csrf)

  const response = await fetch(`${API_BASE_URL}${path}`, {
    credentials: 'include',
    ...options,
    headers,
  })

  if (!response.ok) {
    const detail = await response.text()
    throw new ApiError(detail || response.statusText, response.status)
  }
  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export interface Membership {
  organization_id: string
  organization_name: string
  organization_slug: string
  role: string
}

export interface AuthSession {
  user: { id: string; email: string; full_name?: string | null }
  memberships: Membership[]
}

export interface WorkspaceDto {
  id: string
  organization_id: string
  name: string
  slug: string
  description?: string | null
  settings: Record<string, unknown>
  created_at: string
  updated_at: string
}

export interface DocumentDto {
  id: string
  organization_id: string
  workspace_id: string
  title: string
  file_name: string
  file_type: string
  language?: string | null
  status: 'queued' | 'processing' | 'completed' | 'failed'
  failure_reason?: string | null
  created_at: string
  updated_at: string
}

export interface SearchResponse {
  query: string
  mode: string
  results: Array<{
    document_id: string
    chunk_id?: string | null
    title: string
    snippet: string
    score: number
    source_url?: string | null
  }>
}

export interface SystemStats {
  organizations: number
  users: number
  workspaces: number
  documents: number
  embeddings: number
  storage_bytes: number
  recent_activity: Array<Record<string, unknown>>
}

export interface ProviderConfiguration {
  id: string
  organization_id: string
  workspace_id?: string | null
  provider: 'openai' | 'gemini' | 'ollama'
  display_name: string
  chat_model: string
  embedding_model: string
  base_url?: string | null
  api_key_secret_ref?: string | null
  is_default: boolean
  settings: Record<string, unknown>
}

export interface BillingOverview {
  plan?: { name: string; slug: string; monthly_price_cents: number; limits: Record<string, number | null> } | null
  subscription?: { status: string; billing_interval: string } | null
  usage: Array<{ metric: string; used: number; limit?: number | null; remaining?: number | null }>
  invoices: Array<Record<string, unknown>>
}

export const api = {
  requestMagicLink(email: string) {
    return request<{ message: string; dev_login_url?: string | null }>('/auth/magic-link', {
      method: 'POST',
      body: JSON.stringify({ email }),
    })
  },
  verifyMagicLink(token: string) {
    return request<AuthSession>('/auth/verify', {
      method: 'POST',
      body: JSON.stringify({ token }),
    })
  },
  me() {
    return request<AuthSession>('/auth/me')
  },
  logout() {
    return request<{ message: string }>('/auth/logout', { method: 'POST' })
  },
  workspaces(organizationId: string) {
    return request<WorkspaceDto[]>(`/organizations/${organizationId}/workspaces`)
  },
  createWorkspace(organizationId: string, payload: { name: string; slug: string; description?: string }) {
    return request<WorkspaceDto>(`/organizations/${organizationId}/workspaces`, {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
  documents(organizationId: string, workspaceId: string) {
    return request<DocumentDto[]>(`/organizations/${organizationId}/workspaces/${workspaceId}/documents`)
  },
  document(organizationId: string, documentId: string) {
    return request<DocumentDto>(`/organizations/${organizationId}/documents/${documentId}`)
  },
  uploadDocument(organizationId: string, workspaceId: string, file: File) {
    const body = new FormData()
    body.append('file', file)
    return request<{ document_id: string; version_id: string; status: string }>(
      `/organizations/${organizationId}/workspaces/${workspaceId}/documents`,
      { method: 'POST', body },
    )
  },
  search(organizationId: string, params: URLSearchParams) {
    return request<SearchResponse>(`/organizations/${organizationId}/search?${params.toString()}`)
  },
  createChatSession(organizationId: string, workspaceId: string, title = 'New chat') {
    return request<{ id: string }>(`/organizations/${organizationId}/chat-sessions`, {
      method: 'POST',
      body: JSON.stringify({ workspace_id: workspaceId, title }),
    })
  },
  sendMessage(organizationId: string, sessionId: string, message: string) {
    return request<{
      message: { id: string; role: string; content: string; citations: Array<Record<string, unknown>>; confidence_score: number | null }
      retrieved_context: Array<Record<string, unknown>>
    }>(`/organizations/${organizationId}/chat-sessions/${sessionId}/messages`, {
      method: 'POST',
      body: JSON.stringify({ message }),
    })
  },
  streamMessageUrl(organizationId: string, sessionId: string) {
    return `${API_BASE_URL}/organizations/${organizationId}/chat-sessions/${sessionId}/stream`
  },
  async streamMessage(
    organizationId: string,
    sessionId: string,
    message: string,
    handlers: { token: (value: string) => void; context?: (value: unknown) => void },
  ) {
    const headers = new Headers({ 'content-type': 'application/json' })
    const csrf = csrfToken()
    if (csrf) headers.set('x-csrf-token', csrf)
    const response = await fetch(api.streamMessageUrl(organizationId, sessionId), {
      method: 'POST',
      credentials: 'include',
      headers,
      body: JSON.stringify({ message }),
    })
    if (!response.ok || !response.body) throw new ApiError(await response.text(), response.status)
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let buffer = ''
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      buffer += value
      const events = buffer.split('\n\n')
      buffer = events.pop() ?? ''
      for (const event of events) {
        const eventType = event.match(/^event: (.+)$/m)?.[1]
        const data = event.match(/^data: (.+)$/m)?.[1]
        if (!data) continue
        if (eventType === 'token') handlers.token(JSON.parse(data).token)
        if (eventType === 'context') handlers.context?.(JSON.parse(data))
      }
    }
  },
  stats() {
    return request<SystemStats>('/admin/stats')
  },
  providerConfigs(organizationId: string) {
    return request<ProviderConfiguration[]>(`/organizations/${organizationId}/settings/providers`)
  },
  saveProviderConfig(organizationId: string, payload: Omit<ProviderConfiguration, 'id' | 'organization_id'>) {
    return request<ProviderConfiguration>(`/organizations/${organizationId}/settings/providers`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },
  billingOverview(organizationId: string) {
    return request<BillingOverview>(`/organizations/${organizationId}/billing`)
  },
  changePlan(organizationId: string, plan_slug: string, billing_interval = 'monthly') {
    return request(`/organizations/${organizationId}/billing/subscription`, {
      method: 'POST',
      body: JSON.stringify({ plan_slug, billing_interval }),
    })
  },
}
