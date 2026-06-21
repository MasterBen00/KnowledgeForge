<script setup lang="ts">
import { CheckCircle2 } from '@lucide/vue'
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { useRoute, useRouter } from 'vue-router'
import KfButton from '@/components/ui/KfButton.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const route = useRoute()
const router = useRouter()
const status = ref('Verifying your login link...')

onMounted(async () => {
  const token = String(route.query.token ?? '')
  if (!token) {
    status.value = 'Missing login token.'
    return
  }
  try {
    await app.verifyMagicLink(token)
    status.value = 'Your session is ready.'
    await router.push('/dashboard')
  } catch (error) {
    status.value = error instanceof Error ? error.message : 'Unable to verify login link.'
  }
})
</script>

<template>
  <main class="grid min-h-screen place-items-center bg-[var(--background)] px-4">
    <section class="kf-card w-full max-w-md p-6 text-center">
      <CheckCircle2 class="mx-auto size-10 text-[var(--primary)]" />
      <h1 class="mt-4 text-2xl font-semibold">Login link verified</h1>
      <p class="mt-2 text-sm text-[var(--muted-foreground)]">{{ status }}</p>
      <RouterLink to="/dashboard">
        <KfButton class="mt-5 w-full">Continue</KfButton>
      </RouterLink>
    </section>
  </main>
</template>
