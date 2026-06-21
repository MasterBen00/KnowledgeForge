<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const app = useAppStore()
const workspace = computed(() => app.workspaces.find((item) => item.id === route.params.id) ?? app.workspaces[0])
</script>

<template>
  <div class="grid gap-6">
    <KfCard class="p-6">
      <h2 class="text-2xl font-semibold">{{ workspace?.name }}</h2>
      <p class="mt-2 text-[var(--muted-foreground)]">{{ workspace?.description }}</p>
    </KfCard>
    <KfCard class="p-5">
      <h3 class="font-semibold">Permissions</h3>
      <div class="mt-4 grid gap-3 text-sm md:grid-cols-3">
        <span class="rounded-md bg-[var(--muted)] p-3">Owner: full control</span>
        <span class="rounded-md bg-[var(--muted)] p-3">Admin: manage knowledge</span>
        <span class="rounded-md bg-[var(--muted)] p-3">Member: search and chat</span>
      </div>
    </KfCard>
  </div>
</template>
