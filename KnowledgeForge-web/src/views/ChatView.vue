<script setup lang="ts">
import { SendHorizontal } from '@lucide/vue'
import { ref } from 'vue'
import KfButton from '@/components/ui/KfButton.vue'
import KfCard from '@/components/ui/KfCard.vue'
import { api } from '@/lib/api'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const input = ref('')
const sessionId = ref('')
const messages = ref([
  { role: 'user', content: 'Which runbook covers production deploys?', citations: [] as Array<Record<string, unknown>> },
  {
    role: 'assistant',
    content: 'The production deployment process is covered by the Platform API runbook. Confidence: 84%.',
    citations: [{ title: 'api-runbook.md' }, { title: 'incident-policy.pdf' }],
  },
])
const streaming = ref(false)

async function ensureSession() {
  if (sessionId.value) return sessionId.value
  const workspaceId = app.activeWorkspaceId
  const session = await api.createChatSession(app.activeOrganization.id, workspaceId, 'Workspace chat')
  sessionId.value = session.id
  return session.id
}

async function send() {
  if (!input.value.trim()) return
  const content = input.value
  input.value = ''
  messages.value.push({ role: 'user', content, citations: [] })
  const assistant = { role: 'assistant', content: '', citations: [] as Array<Record<string, unknown>> }
  messages.value.push(assistant)
  streaming.value = true
  try {
    const id = await ensureSession()
    await api.streamMessage(app.activeOrganization.id, id, content, {
      token: (token) => {
        assistant.content += token
      },
      context: (context) => {
        assistant.citations = Array.isArray(context) ? (context as Array<Record<string, unknown>>) : []
      },
    })
  } catch {
    const id = await ensureSession()
    const response = await api.sendMessage(app.activeOrganization.id, id, content)
    assistant.content = response.message.content
    assistant.citations = response.message.citations
  } finally {
    streaming.value = false
  }
}
</script>

<template>
  <div class="grid min-h-[calc(100vh-7rem)] gap-4 lg:grid-cols-[300px_1fr]">
    <KfCard class="p-4">
      <h2 class="font-semibold">Sessions</h2>
      <div class="mt-4 grid gap-2 text-sm">
        <span class="rounded-md bg-[var(--muted)] p-3">Workspace chat</span>
        <span class="rounded-md p-3 text-[var(--muted-foreground)]">Security FAQ</span>
      </div>
    </KfCard>
    <KfCard class="grid grid-rows-[1fr_auto] overflow-hidden">
      <div class="grid content-start gap-4 p-5">
        <div
          v-for="(message, index) in messages"
          :key="index"
          class="max-w-3xl rounded-md p-4"
          :class="message.role === 'user' ? 'bg-[var(--muted)]' : 'ml-auto border border-[var(--border)]'"
        >
          {{ message.content || (streaming ? 'Thinking...' : '') }}
          <div class="mt-3 flex gap-2 text-xs text-[var(--muted-foreground)]">
            <span v-for="citation in message.citations" :key="String(citation.chunk_id ?? citation.title)" class="rounded-md bg-[var(--muted)] px-2 py-1">{{ citation.title }}</span>
          </div>
        </div>
      </div>
      <div class="border-t border-[var(--border)] p-4">
        <div class="flex gap-3">
          <textarea v-model="input" class="kf-focus min-h-12 flex-1 resize-none rounded-md border border-[var(--border)] bg-[var(--background)] px-3 py-3" placeholder="Ask workspace knowledge" @keydown.ctrl.enter="send"></textarea>
          <KfButton size="icon" :disabled="streaming" @click="send"><SendHorizontal class="size-4" /></KfButton>
        </div>
      </div>
    </KfCard>
  </div>
</template>
