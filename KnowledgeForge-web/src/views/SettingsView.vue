<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import KfButton from '@/components/ui/KfButton.vue'
import KfCard from '@/components/ui/KfCard.vue'
import { api, type BillingOverview, type ProviderConfiguration } from '@/lib/api'
import { useAppStore } from '@/stores/app'

const app = useAppStore()
const status = ref('')
const providers = ref<ProviderConfiguration[]>([])
const billing = ref<BillingOverview | null>(null)
const form = reactive({
  provider: 'openai' as 'openai' | 'gemini' | 'ollama',
  display_name: 'OpenAI Production',
  chat_model: 'gpt-4.1-mini',
  embedding_model: 'text-embedding-3-small',
  base_url: '',
  api_key_secret_ref: 'OPENAI_API_KEY',
  is_default: true,
  workspace_id: null as string | null,
  settings: {} as Record<string, unknown>,
})

async function load() {
  try {
    providers.value = await api.providerConfigs(app.activeOrganization.id)
    billing.value = await api.billingOverview(app.activeOrganization.id)
  } catch {
    status.value = 'Settings API is not reachable; showing local defaults.'
  }
}

async function saveProvider() {
  status.value = 'Saving provider configuration...'
  try {
    const saved = await api.saveProviderConfig(app.activeOrganization.id, form)
    providers.value = [saved, ...providers.value.filter((item) => item.id !== saved.id)]
    status.value = 'Provider configuration saved.'
  } catch (error) {
    status.value = error instanceof Error ? error.message : 'Unable to save provider configuration.'
  }
}

async function changePlan(plan: string) {
  status.value = `Switching to ${plan}...`
  try {
    await api.changePlan(app.activeOrganization.id, plan)
    billing.value = await api.billingOverview(app.activeOrganization.id)
    status.value = 'Plan updated.'
  } catch (error) {
    status.value = error instanceof Error ? error.message : 'Unable to change plan.'
  }
}

onMounted(load)
</script>

<template>
  <div class="grid gap-5 lg:grid-cols-2">
    <KfCard class="p-5">
      <h2 class="font-semibold">AI providers</h2>
      <div class="mt-4 grid gap-3">
        <select v-model="form.provider" class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3">
          <option value="openai">OpenAI</option>
          <option value="gemini">Gemini</option>
          <option value="ollama">Ollama</option>
        </select>
        <input v-model="form.display_name" class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" placeholder="Display name" />
        <input v-model="form.chat_model" class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" placeholder="Chat model" />
        <input v-model="form.embedding_model" class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" placeholder="Embedding model" />
        <input v-model="form.base_url" class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" placeholder="Base URL for Ollama or compatible APIs" />
        <input v-model="form.api_key_secret_ref" class="kf-focus h-10 rounded-md border border-[var(--border)] bg-[var(--background)] px-3" placeholder="Secret reference, not raw key" />
        <label class="flex items-center gap-2 text-sm"><input v-model="form.is_default" type="checkbox" /> Default provider</label>
        <KfButton @click="saveProvider">Save provider</KfButton>
      </div>
      <div class="mt-5 grid gap-2 text-sm">
        <span v-for="provider in providers" :key="provider.id" class="rounded-md bg-[var(--muted)] p-3">
          {{ provider.display_name }} - {{ provider.provider }} - {{ provider.chat_model }}
        </span>
      </div>
    </KfCard>

    <KfCard class="p-5">
      <h2 class="font-semibold">Billing and quotas</h2>
      <div class="mt-4 grid gap-3 text-sm">
        <p class="rounded-md bg-[var(--muted)] p-3">
          Current plan: {{ billing?.plan?.name ?? 'Starter fallback' }}
        </p>
        <div class="grid grid-cols-3 gap-2">
          <KfButton variant="secondary" size="sm" @click="changePlan('starter')">Starter</KfButton>
          <KfButton variant="secondary" size="sm" @click="changePlan('growth')">Growth</KfButton>
          <KfButton variant="secondary" size="sm" @click="changePlan('enterprise')">Enterprise</KfButton>
        </div>
        <div v-for="item in billing?.usage ?? []" :key="item.metric" class="rounded-md bg-[var(--muted)] p-3">
          <strong class="capitalize">{{ item.metric.replace('_', ' ') }}</strong>
          <p class="text-[var(--muted-foreground)]">{{ item.used }} used / {{ item.limit ?? 'unlimited' }}</p>
        </div>
      </div>
    </KfCard>

    <KfCard class="p-5">
      <h2 class="font-semibold">Security</h2>
      <div class="mt-4 grid gap-3 text-sm">
        <label class="flex items-center justify-between rounded-md bg-[var(--muted)] p-3">Require verified email<input type="checkbox" checked /></label>
        <label class="flex items-center justify-between rounded-md bg-[var(--muted)] p-3">Audit admin actions<input type="checkbox" checked /></label>
        <label class="flex items-center justify-between rounded-md bg-[var(--muted)] p-3">Rate limit API<input type="checkbox" checked /></label>
      </div>
    </KfCard>

    <KfCard class="p-5">
      <h2 class="font-semibold">Status</h2>
      <p class="mt-4 text-sm text-[var(--muted-foreground)]">{{ status || 'Settings are ready.' }}</p>
    </KfCard>
  </div>
</template>
