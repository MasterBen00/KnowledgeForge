<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import KfCard from '@/components/ui/KfCard.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
onMounted(() => app.loadDocuments().catch(() => undefined))
</script>

<template>
  <KfCard class="overflow-hidden">
    <table class="w-full border-collapse text-left text-sm">
      <thead class="bg-[var(--muted)] text-[var(--muted-foreground)]">
        <tr>
          <th class="px-4 py-3 font-medium">Document</th>
          <th class="px-4 py-3 font-medium">Workspace</th>
          <th class="px-4 py-3 font-medium">Status</th>
          <th class="px-4 py-3 font-medium">Chunks</th>
          <th class="px-4 py-3 font-medium">Updated</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="doc in app.documents" :key="doc.id" class="border-t border-[var(--border)]">
          <td class="px-4 py-3">
            <RouterLink :to="`/documents/${doc.id}`" class="font-medium">{{ doc.title }}</RouterLink>
            <p class="text-xs text-[var(--muted-foreground)]">{{ doc.type }} · {{ doc.author }}</p>
          </td>
          <td class="px-4 py-3">{{ doc.workspace }}</td>
          <td class="px-4 py-3"><span class="rounded-md bg-[var(--muted)] px-2 py-1 text-xs capitalize">{{ doc.status }}</span></td>
          <td class="px-4 py-3">{{ doc.chunks }}</td>
          <td class="px-4 py-3">{{ doc.updatedAt }}</td>
        </tr>
      </tbody>
    </table>
  </KfCard>
</template>
