<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import KfButton from '@/components/ui/KfButton.vue'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const app = useAppStore()
const doc = computed(() => app.documents.find((item) => item.id === route.params.id) ?? app.documents[0])
</script>

<template>
  <div class="grid gap-6 lg:grid-cols-[1fr_340px]">
    <KfCard class="p-6">
      <h2 class="text-2xl font-semibold">{{ doc?.title }}</h2>
      <p class="mt-2 text-[var(--muted-foreground)]">{{ doc?.workspace }} · {{ doc?.type }} · {{ doc?.status }}</p>
      <div class="mt-6 rounded-md bg-[var(--muted)] p-5 text-sm">
        Extracted text preview and source highlights will render here after ingestion completes.
      </div>
    </KfCard>
    <KfCard class="p-5">
      <h3 class="font-semibold">Version history</h3>
      <div class="mt-4 grid gap-3 text-sm">
        <span class="rounded-md bg-[var(--muted)] p-3">v3 · current · {{ doc?.updatedAt }}</span>
        <span class="rounded-md bg-[var(--muted)] p-3">v2 · restored candidate</span>
        <span class="rounded-md bg-[var(--muted)] p-3">v1 · original upload</span>
      </div>
      <KfButton variant="secondary" class="mt-4 w-full">Compare versions</KfButton>
    </KfCard>
  </div>
</template>
