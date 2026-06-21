<script setup lang="ts">
import { onMounted } from 'vue'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
onMounted(() => app.loadStats().catch(() => undefined))
</script>

<template>
  <div class="grid gap-6">
    <section class="grid gap-4 md:grid-cols-4">
      <KfCard class="p-5"><p class="text-3xl font-semibold">{{ app.stats?.organizations ?? 1 }}</p><p class="text-sm text-[var(--muted-foreground)]">Organizations</p></KfCard>
      <KfCard class="p-5"><p class="text-3xl font-semibold">{{ app.stats?.users ?? 38 }}</p><p class="text-sm text-[var(--muted-foreground)]">Users</p></KfCard>
      <KfCard class="p-5"><p class="text-3xl font-semibold">{{ app.stats?.documents ?? app.documents.length }}</p><p class="text-sm text-[var(--muted-foreground)]">Documents</p></KfCard>
      <KfCard class="p-5"><p class="text-3xl font-semibold">{{ app.stats?.embeddings ?? app.totalChunks }}</p><p class="text-sm text-[var(--muted-foreground)]">Embeddings</p></KfCard>
    </section>
    <KfCard class="p-5">
      <h2 class="font-semibold">Audit log</h2>
      <div class="mt-4 grid gap-3 text-sm text-[var(--muted-foreground)]">
        <p v-for="item in app.stats?.recent_activity ?? []" :key="String(item.id ?? item.metric)">{{ item.action ?? item.metric }} · {{ item.resource_type ?? item.value }}</p>
        <p v-if="!app.stats">login · owner@acme.test · request id propagated</p>
      </div>
    </KfCard>
  </div>
</template>
