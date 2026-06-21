<script setup lang="ts">
import { ArrowRight, Database, FileText, MessageSquareText, ShieldCheck } from '@lucide/vue'
import { RouterLink } from 'vue-router'
import KfButton from '@/components/ui/KfButton.vue'
</script>

<template>
  <main class="min-h-screen bg-[var(--background)] text-[var(--foreground)]">
    <section class="mx-auto grid min-h-[88vh] max-w-7xl gap-10 px-6 py-8 lg:grid-cols-[1.05fr_0.95fr] lg:items-center">
      <div>
        <div class="mb-6 flex items-center gap-3">
          <span class="flex size-11 items-center justify-center rounded-md bg-[var(--primary)]">
            <Database class="size-5 text-[var(--primary-foreground)]" />
          </span>
          <strong class="text-xl font-semibold">KnowledgeForge</strong>
        </div>
        <h1 class="max-w-3xl text-5xl font-semibold leading-tight tracking-normal md:text-7xl">
          KnowledgeForge
        </h1>
        <p class="mt-5 max-w-2xl text-lg text-[var(--muted-foreground)]">
          AI-powered team knowledge base and RAG platform for documents, repositories, chats,
          citations, and organization-grade governance.
        </p>
        <div class="mt-8 flex flex-wrap gap-3">
          <RouterLink to="/login">
            <KfButton>
              Start securely
              <ArrowRight class="size-4" />
            </KfButton>
          </RouterLink>
          <RouterLink to="/dashboard">
            <KfButton variant="secondary">View app</KfButton>
          </RouterLink>
        </div>
      </div>

      <div class="kf-card grid gap-4 p-4 shadow-sm">
        <div class="grid grid-cols-3 gap-3">
          <div class="rounded-md bg-[var(--muted)] p-4">
            <FileText class="mb-8 size-5 text-[var(--primary)]" />
            <p class="text-sm font-medium">148 docs</p>
          </div>
          <div class="rounded-md bg-[var(--muted)] p-4">
            <MessageSquareText class="mb-8 size-5 text-[var(--primary)]" />
            <p class="text-sm font-medium">42 chats</p>
          </div>
          <div class="rounded-md bg-[var(--muted)] p-4">
            <ShieldCheck class="mb-8 size-5 text-[var(--primary)]" />
            <p class="text-sm font-medium">RBAC</p>
          </div>
        </div>
        <div class="rounded-md border border-[var(--border)] p-5">
          <p class="text-sm text-[var(--muted-foreground)]">Latest answer</p>
          <p class="mt-2 text-lg font-medium">
            “The deployment checklist lives in Platform, cites the API runbook, and has 84%
            confidence.”
          </p>
          <div class="mt-4 flex gap-2 text-xs text-[var(--muted-foreground)]">
            <span class="rounded-md bg-[var(--muted)] px-2 py-1">api-runbook.md</span>
            <span class="rounded-md bg-[var(--muted)] px-2 py-1">incident-policy.pdf</span>
          </div>
        </div>
      </div>
    </section>
  </main>
</template>
