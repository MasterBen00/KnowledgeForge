<script setup lang="ts">
import { Search } from '@lucide/vue'
import { ref } from 'vue'
import KfButton from '@/components/ui/KfButton.vue'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const query = ref('')
const mode = ref('hybrid')

async function submit() {
  if (!query.value.trim()) return
  await app.search(query.value, mode.value, app.activeWorkspaceId)
}
</script>

<template>
  <div class="grid gap-5">
    <KfCard class="p-4">
      <div class="flex gap-3">
        <input v-model="query" class="kf-focus h-11 flex-1 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" placeholder="Search documents, chunks, citations, and code" @keyup.enter="submit" />
        <select v-model="mode" class="kf-focus h-11 rounded-md border border-[var(--border)] bg-[var(--background)] px-3">
          <option value="hybrid">Hybrid</option>
          <option value="semantic">Semantic</option>
          <option value="keyword">Keyword</option>
        </select>
        <KfButton @click="submit"><Search class="size-4" />Search</KfButton>
      </div>
      <div class="mt-3 flex flex-wrap gap-2 text-xs text-[var(--muted-foreground)]">
        <span class="rounded-md bg-[var(--muted)] px-2 py-1">Hybrid</span>
        <span class="rounded-md bg-[var(--muted)] px-2 py-1">Workspace</span>
        <span class="rounded-md bg-[var(--muted)] px-2 py-1">File type</span>
        <span class="rounded-md bg-[var(--muted)] px-2 py-1">Date</span>
      </div>
    </KfCard>
    <KfCard v-for="result in app.searchResults?.results ?? []" :key="result.chunk_id ?? result.document_id" class="p-5">
      <p class="font-semibold">{{ result.title }}</p>
      <p class="mt-2 text-sm text-[var(--muted-foreground)]">{{ result.snippet }}</p>
      <p class="mt-3 text-xs text-[var(--muted-foreground)]">Score {{ Math.round(result.score * 100) }}%</p>
    </KfCard>
    <KfCard v-if="app.searchResults && app.searchResults.results.length === 0" class="p-5 text-sm text-[var(--muted-foreground)]">No results found.</KfCard>
  </div>
</template>
