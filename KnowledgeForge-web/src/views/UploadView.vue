<script setup lang="ts">
import { FileArchive, UploadCloud } from '@lucide/vue'
import { ref } from 'vue'
import KfButton from '@/components/ui/KfButton.vue'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const status = ref('')
const workspaceId = ref(app.activeWorkspaceId)

async function upload(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  status.value = 'Uploading and queueing ingestion...'
  try {
    await app.upload(file, workspaceId.value)
    status.value = 'Upload accepted. Background processing has been queued.'
  } catch (error) {
    status.value = error instanceof Error ? error.message : 'Upload failed'
  }
}
</script>

<template>
  <div class="grid gap-6 lg:grid-cols-[1fr_360px]">
    <KfCard class="p-6">
      <div class="grid min-h-80 place-items-center rounded-md border border-dashed border-[var(--border)] bg-[var(--muted)] p-8 text-center">
        <div>
          <UploadCloud class="mx-auto size-10 text-[var(--primary)]" />
          <h2 class="mt-4 text-xl font-semibold">Upload documents and repositories</h2>
          <p class="mt-2 text-sm text-[var(--muted-foreground)]">PDF, DOCX, TXT, Markdown, CSV, JSON, HTML, code files, ZIP archives.</p>
          <select v-model="workspaceId" class="kf-focus mt-5 h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3">
            <option v-for="workspace in app.workspaces" :key="workspace.id" :value="workspace.id">{{ workspace.name }}</option>
          </select>
          <label class="mt-4 inline-flex">
            <input class="hidden" type="file" @change="upload" />
            <span class="inline-flex h-10 cursor-pointer items-center rounded-md bg-[var(--primary)] px-4 text-sm font-medium text-[var(--primary-foreground)]">Choose files</span>
          </label>
          <p v-if="status" class="mt-4 text-sm text-[var(--muted-foreground)]">{{ status }}</p>
        </div>
      </div>
    </KfCard>
    <KfCard class="p-5">
      <FileArchive class="mb-4 size-5 text-[var(--primary)]" />
      <h3 class="font-semibold">Ingestion stages</h3>
      <ol class="mt-4 grid gap-3 text-sm text-[var(--muted-foreground)]">
        <li>1. Validate file and store version</li>
        <li>2. Extract text and detect language</li>
        <li>3. Chunk, embed, and index vectors</li>
        <li>4. Enable citations in chat</li>
      </ol>
    </KfCard>
  </div>
</template>
