<script setup lang="ts">
import { cn } from '@/lib/cn'

defineProps<{ class?: string }>()
</script>

<template>
  <section :class="cn('kf-card', $props.class)">
    <slot />
  </section>
</template>
