<script setup lang="ts">
import { Activity, Database, FileText, Users } from '@lucide/vue'
import { onMounted } from 'vue'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
onMounted(() => {
  app.loadDocuments().catch(() => undefined)
  app.loadStats().catch(() => undefined)
})
</script>

<template>
  <div class="grid gap-6">
    <section class="grid gap-4 md:grid-cols-4">
      <KfCard class="p-5">
        <FileText class="mb-4 size-5 text-[var(--primary)]" />
        <p class="text-3xl font-semibold">{{ app.stats?.documents ?? app.documents.length }}</p>
        <p class="text-sm text-[var(--muted-foreground)]">Documents</p>
      </KfCard>
      <KfCard class="p-5">
        <Database class="mb-4 size-5 text-[var(--primary)]" />
        <p class="text-3xl font-semibold">{{ app.stats?.embeddings ?? app.totalChunks }}</p>
        <p class="text-sm text-[var(--muted-foreground)]">Indexed chunks</p>
      </KfCard>
      <KfCard class="p-5">
        <Activity class="mb-4 size-5 text-[var(--primary)]" />
        <p class="text-3xl font-semibold">{{ app.processingDocuments }}</p>
        <p class="text-sm text-[var(--muted-foreground)]">Active jobs</p>
      </KfCard>
      <KfCard class="p-5">
        <Users class="mb-4 size-5 text-[var(--primary)]" />
        <p class="text-3xl font-semibold">{{ app.stats?.users ?? 38 }}</p>
        <p class="text-sm text-[var(--muted-foreground)]">Members</p>
      </KfCard>
    </section>

    <section class="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
      <KfCard class="p-5">
        <h2 class="text-base font-semibold">Processing pipeline</h2>
        <div class="mt-5 grid gap-3">
          <div v-for="doc in app.documents" :key="doc.id" class="flex items-center justify-between border-b border-[var(--border)] pb-3 last:border-0">
            <div>
              <p class="font-medium">{{ doc.title }}</p>
              <p class="text-sm text-[var(--muted-foreground)]">{{ doc.workspace }} · {{ doc.type }}</p>
            </div>
            <span class="rounded-md bg-[var(--muted)] px-2 py-1 text-xs capitalize">{{ doc.status }}</span>
          </div>
        </div>
      </KfCard>

      <KfCard class="p-5">
        <h2 class="text-base font-semibold">Recent activity</h2>
        <div class="mt-5 grid gap-4 text-sm">
          <p>Magic-link login completed for owner@acme.test</p>
          <p>Platform workspace indexed 94 chunks</p>
          <p>Revenue member invited with Admin role</p>
          <p>Chat answer cited 2 source documents</p>
        </div>
      </KfCard>
    </section>
  </div>
</template>
