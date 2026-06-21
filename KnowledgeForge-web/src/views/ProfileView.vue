<script setup lang="ts">
import KfCard from '@/components/ui/KfCard.vue'
</script>

<template>
  <KfCard class="max-w-2xl p-6">
    <h2 class="text-xl font-semibold">Profile</h2>
    <div class="mt-5 grid gap-4">
      <label class="grid gap-2 text-sm">Email<input class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" value="owner@acme.test" /></label>
      <label class="grid gap-2 text-sm">Name<input class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" value="Acme Owner" /></label>
    </div>
  </KfCard>
</template>
