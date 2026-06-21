<script setup lang="ts">
import { cn } from '@/lib/cn'

defineProps<{
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'icon'
  class?: string
}>()
</script>

<template>
  <button
    :class="
      cn(
        'kf-focus inline-flex items-center justify-center gap-2 rounded-md border font-medium transition',
        size === 'sm' && 'h-8 px-3 text-sm',
        size === 'icon' && 'size-9 p-0',
        (!size || size === 'md') && 'h-10 px-4 text-sm',
        (!variant || variant === 'primary') &&
          'border-transparent bg-[var(--primary)] text-[var(--primary-foreground)] hover:brightness-95',
        variant === 'secondary' &&
          'border-[var(--border)] bg-[var(--muted)] text-[var(--foreground)] hover:bg-[color-mix(in_srgb,var(--muted)_78%,var(--foreground))]',
        variant === 'ghost' && 'border-transparent bg-transparent hover:bg-[var(--muted)]',
        variant === 'danger' &&
          'border-transparent bg-[var(--danger)] text-white hover:brightness-95',
        $props.class,
      )
    "
  >
    <slot />
  </button>
</template>
