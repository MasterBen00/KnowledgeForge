import { defineStore } from 'pinia'
import { api, type AuthSession, type DocumentDto, type SearchResponse, type SystemStats, type WorkspaceDto } from '@/lib/api'

export type ProcessingStatus = 'queued' | 'processing' | 'completed' | 'failed'

export interface Workspace {
  id: string
  name: string
  slug: string
  description: string
  documents: number
  members: number
}

export interface KnowledgeDocument {
  id: string
  title: string
  type: string
  status: ProcessingStatus
  workspace: string
  workspaceId: string
  author: string
  updatedAt: string
  chunks: number
  failureReason?: string | null
}

const seedWorkspaces: Workspace[] = [
  {
    id: 'ws_platform',
    name: 'Platform',
    slug: 'platform',
    description: 'Engineering decisions, source exports, incidents, and API runbooks.',
    documents: 148,
    members: 18,
  },
  {
    id: 'ws_revenue',
    name: 'Revenue',
    slug: 'revenue',
    description: 'Sales enablement, customer notes, proposals, and market research.',
    documents: 82,
    members: 11,
  },
  {
    id: 'ws_ops',
    name: 'Operations',
    slug: 'operations',
    description: 'Policies, onboarding, vendor contracts, and internal procedures.',
    documents: 64,
    members: 9,
  },
]

const seedDocuments: KnowledgeDocument[] = [
  {
    id: 'doc_1',
    title: 'RAG Evaluation Playbook',
    type: 'Markdown',
    status: 'completed',
    workspace: 'Platform',
    workspaceId: 'ws_platform',
    author: 'Maya Chen',
    updatedAt: 'Today',
    chunks: 94,
  },
  {
    id: 'doc_2',
    title: 'Customer Security FAQ',
    type: 'DOCX',
    status: 'processing',
    workspace: 'Revenue',
    workspaceId: 'ws_revenue',
    author: 'Sam Rivera',
    updatedAt: 'Yesterday',
    chunks: 41,
  },
]

function mapWorkspace(item: WorkspaceDto): Workspace {
  return {
    id: item.id,
    name: item.name,
    slug: item.slug,
    description: item.description ?? '',
    documents: 0,
    members: 0,
  }
}

function mapDocument(item: DocumentDto, workspaces: Workspace[]): KnowledgeDocument {
  const workspace = workspaces.find((entry) => entry.id === item.workspace_id)
  return {
    id: item.id,
    title: item.title,
    type: item.file_type.toUpperCase(),
    status: item.status,
    workspace: workspace?.name ?? 'Workspace',
    workspaceId: item.workspace_id,
    author: 'Current user',
    updatedAt: new Date(item.updated_at).toLocaleDateString(),
    chunks: 0,
    failureReason: item.failure_reason,
  }
}

export const useAppStore = defineStore('knowledgeforge', {
  state: () => ({
    darkMode: false,
    loading: false,
    error: '',
    auth: null as AuthSession | null,
    activeOrganization: {
      id: 'org_kforge',
      name: 'Acme Research',
      slug: 'acme-research',
      role: 'Owner',
    },
    workspaces: seedWorkspaces,
    documents: seedDocuments,
    searchResults: null as SearchResponse | null,
    stats: null as SystemStats | null,
  }),
  getters: {
    completedDocuments: (state) => state.documents.filter((item) => item.status === 'completed').length,
    processingDocuments: (state) =>
      state.documents.filter((item) => item.status === 'processing' || item.status === 'queued').length,
    totalChunks: (state) => state.documents.reduce((sum, item) => sum + item.chunks, 0),
    activeWorkspaceId: (state) => state.workspaces[0]?.id ?? '',
  },
  actions: {
    toggleDarkMode() {
      this.darkMode = !this.darkMode
      document.documentElement.classList.toggle('dark', this.darkMode)
    },
    async bootstrap() {
      try {
        this.auth = await api.me()
        const membership = this.auth.memberships[0]
        if (membership) {
          this.activeOrganization = {
            id: membership.organization_id,
            name: membership.organization_name,
            slug: membership.organization_slug,
            role: membership.role,
          }
          await this.loadWorkspaces()
        }
      } catch {
        // Keep seed data visible when the API is not running or no session exists.
      }
    },
    async requestMagicLink(email: string) {
      return api.requestMagicLink(email)
    },
    async verifyMagicLink(token: string) {
      this.auth = await api.verifyMagicLink(token)
      await this.bootstrap()
    },
    async loadWorkspaces() {
      this.loading = true
      try {
        const items = await api.workspaces(this.activeOrganization.id)
        if (items.length) this.workspaces = items.map(mapWorkspace)
        await this.loadDocuments()
      } finally {
        this.loading = false
      }
    },
    async createWorkspace(payload: { name: string; slug: string; description?: string }) {
      const workspace = await api.createWorkspace(this.activeOrganization.id, payload)
      this.workspaces.unshift(mapWorkspace(workspace))
    },
    async loadDocuments(workspaceId?: string) {
      const targetWorkspaceId = workspaceId ?? this.activeWorkspaceId
      if (!targetWorkspaceId) return
      const docs = await api.documents(this.activeOrganization.id, targetWorkspaceId)
      this.documents = docs.map((item) => mapDocument(item, this.workspaces))
    },
    async upload(file: File, workspaceId?: string) {
      const targetWorkspaceId = workspaceId ?? this.activeWorkspaceId
      if (!targetWorkspaceId) throw new Error('Select a workspace before uploading')
      await api.uploadDocument(this.activeOrganization.id, targetWorkspaceId, file)
      await this.loadDocuments(targetWorkspaceId)
    },
    async search(query: string, mode = 'hybrid', workspaceId?: string) {
      const params = new URLSearchParams({ q: query, mode })
      if (workspaceId) params.set('workspace_id', workspaceId)
      this.searchResults = await api.search(this.activeOrganization.id, params)
    },
    async loadStats() {
      this.stats = await api.stats()
    },
  },
})
