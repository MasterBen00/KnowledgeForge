<script setup lang="ts">
import {
  Bell,
  BookOpen,
  Building2,
  Database,
  LayoutDashboard,
  MessageSquareText,
  Moon,
  Search,
  Settings,
  ShieldCheck,
  Sun,
  UploadCloud,
  UserRound,
} from '@lucide/vue'
import { RouterLink, useRoute } from 'vue-router'
import KfButton from '@/components/ui/KfButton.vue'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const app = useAppStore()

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/workspaces', label: 'Workspaces', icon: Building2 },
  { path: '/documents', label: 'Documents', icon: BookOpen },
  { path: '/upload', label: 'Upload', icon: UploadCloud },
  { path: '/search', label: 'Search', icon: Search },
  { path: '/chat', label: 'Chat', icon: MessageSquareText },
  { path: '/admin', label: 'Admin', icon: ShieldCheck },
  { path: '/settings', label: 'Settings', icon: Settings },
]
</script>

<template>
  <div class="min-h-screen bg-[var(--background)] text-[var(--foreground)]">
    <aside
      class="fixed inset-y-0 left-0 hidden w-68 border-r border-[var(--border)] bg-[var(--card)] px-4 py-5 lg:block"
    >
      <RouterLink to="/" class="flex items-center gap-3">
        <span class="flex size-10 items-center justify-center rounded-md bg-[var(--primary)]">
          <Database class="size-5 text-[var(--primary-foreground)]" />
        </span>
        <span>
          <strong class="block text-base font-semibold">KnowledgeForge</strong>
          <span class="text-xs text-[var(--muted-foreground)]">RAG command center</span>
        </span>
      </RouterLink>

      <nav class="mt-8 grid gap-1">
        <RouterLink
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="flex h-10 items-center gap-3 rounded-md px-3 text-sm text-[var(--muted-foreground)] transition hover:bg-[var(--muted)] hover:text-[var(--foreground)]"
          :class="route.path.startsWith(item.path) && 'bg-[var(--muted)] text-[var(--foreground)]'"
        >
          <component :is="item.icon" class="size-4" />
          {{ item.label }}
        </RouterLink>
      </nav>
    </aside>

    <div class="lg:pl-68">
      <header
        class="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-[var(--border)] bg-[color-mix(in_srgb,var(--background)_88%,transparent)] px-4 backdrop-blur md:px-8"
      >
        <div>
          <p class="text-xs text-[var(--muted-foreground)]">{{ app.activeOrganization.name }}</p>
          <h1 class="text-lg font-semibold">{{ route.meta.title ?? 'KnowledgeForge' }}</h1>
        </div>
        <div class="flex items-center gap-2">
          <KfButton variant="ghost" size="icon" aria-label="Notifications">
            <Bell class="size-4" />
          </KfButton>
          <KfButton variant="ghost" size="icon" aria-label="Toggle theme" @click="app.toggleDarkMode">
            <Sun v-if="app.darkMode" class="size-4" />
            <Moon v-else class="size-4" />
          </KfButton>
          <RouterLink to="/profile">
            <KfButton variant="secondary" size="sm">
              <UserRound class="size-4" />
              Profile
            </KfButton>
          </RouterLink>
        </div>
      </header>

      <main class="px-4 py-6 md:px-8">
        <RouterView />
      </main>
    </div>
  </div>
</template>
