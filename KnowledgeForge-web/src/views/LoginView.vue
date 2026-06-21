<script setup lang="ts">
import { Mail } from '@lucide/vue'
import { ref } from 'vue'
import KfButton from '@/components/ui/KfButton.vue'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const email = ref('')
const message = ref('')
const devLink = ref('')
const loading = ref(false)

async function submit() {
  loading.value = true
  message.value = ''
  try {
    const response = await app.requestMagicLink(email.value)
    message.value = response.message
    devLink.value = response.dev_login_url ?? ''
  } catch (error) {
    message.value = error instanceof Error ? error.message : 'Unable to send magic link'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="grid min-h-screen place-items-center bg-[var(--background)] px-4">
    <section class="kf-card w-full max-w-md p-6">
      <h1 class="text-2xl font-semibold">Sign in</h1>
      <p class="mt-2 text-sm text-[var(--muted-foreground)]">Passwordless access only.</p>
      <label class="mt-6 block text-sm font-medium" for="email">Email</label>
      <input
        id="email"
        v-model="email"
        class="kf-focus mt-2 h-11 w-full rounded-md border border-[var(--border)] bg-[var(--background)] px-3"
        type="email"
        placeholder="you@company.com"
      />
      <KfButton class="mt-4 w-full" :disabled="loading || !email" @click="submit">
        <Mail class="size-4" />
        {{ loading ? 'Sending...' : 'Send magic link' }}
      </KfButton>
      <p v-if="message" class="mt-4 text-sm text-[var(--muted-foreground)]">{{ message }}</p>
      <a v-if="devLink" class="mt-3 block text-sm text-[var(--primary)]" :href="devLink">Open local dev login link</a>
    </section>
  </main>
</template>
