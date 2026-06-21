<script setup lang="ts">
import { ArrowRight, Plus } from '@lucide/vue'
import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import KfButton from '@/components/ui/KfButton.vue'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const name = ref('')

async function createWorkspace() {
  if (!name.value.trim()) return
  const slug = name.value.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '')
  await app.createWorkspace({ name: name.value, slug, description: 'New workspace' })
  name.value = ''
}
</script>

<template>
  <div class="grid gap-5">
    <div class="flex items-center justify-between">
      <p class="text-sm text-[var(--muted-foreground)]">Create collections for teams, repositories, and operating domains.</p>
      <div class="flex gap-2">
        <input v-model="name" class="kf-focus h-9 rounded-md border border-[var(--border)] bg-[var(--background)] px-3 text-sm" placeholder="Workspace name" />
        <KfButton size="sm" @click="createWorkspace"><Plus class="size-4" />New</KfButton>
      </div>
    </div>
    <section class="grid gap-4 md:grid-cols-3">
      <KfCard v-for="workspace in app.workspaces" :key="workspace.id" class="p-5">
        <h2 class="text-lg font-semibold">{{ workspace.name }}</h2>
        <p class="mt-2 min-h-12 text-sm text-[var(--muted-foreground)]">{{ workspace.description }}</p>
        <div class="mt-5 flex items-center justify-between text-sm">
          <span>{{ workspace.documents }} docs · {{ workspace.members }} members</span>
          <RouterLink :to="`/workspaces/${workspace.id}`" class="text-[var(--primary)]">
            <ArrowRight class="size-4" />
          </RouterLink>
        </div>
      </KfCard>
    </section>
  </div>
</template>
