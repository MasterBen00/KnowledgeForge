import { createRouter, createWebHistory } from 'vue-router'
import AppShell from '@/components/layout/AppShell.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'landing',
      meta: { public: true },
      component: () => import('@/views/LandingView.vue'),
    },
    {
      path: '/login',
      name: 'login',
      meta: { public: true },
      component: () => import('@/views/LoginView.vue'),
    },
    {
      path: '/auth/verify',
      name: 'verify',
      meta: { public: true },
      component: () => import('@/views/VerifyView.vue'),
    },
    {
      path: '/',
      component: AppShell,
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          meta: { title: 'Dashboard' },
          component: () => import('@/views/DashboardView.vue'),
        },
        {
          path: 'workspaces',
          name: 'workspaces',
          meta: { title: 'Workspaces' },
          component: () => import('@/views/WorkspacesView.vue'),
        },
        {
          path: 'workspaces/:id',
          name: 'workspace-details',
          meta: { title: 'Workspace Details' },
          component: () => import('@/views/WorkspaceDetailsView.vue'),
        },
        {
          path: 'upload',
          name: 'upload',
          meta: { title: 'Upload Knowledge' },
          component: () => import('@/views/UploadView.vue'),
        },
        {
          path: 'documents',
          name: 'documents',
          meta: { title: 'Document Library' },
          component: () => import('@/views/DocumentsView.vue'),
        },
        {
          path: 'documents/:id',
          name: 'document-details',
          meta: { title: 'Document Details' },
          component: () => import('@/views/DocumentDetailsView.vue'),
        },
        {
          path: 'search',
          name: 'search',
          meta: { title: 'Search' },
          component: () => import('@/views/SearchView.vue'),
        },
        {
          path: 'chat',
          name: 'chat',
          meta: { title: 'Chat With Knowledge' },
          component: () => import('@/views/ChatView.vue'),
        },
        {
          path: 'admin',
          name: 'admin',
          meta: { title: 'Admin Dashboard' },
          component: () => import('@/views/AdminView.vue'),
        },
        {
          path: 'profile',
          name: 'profile',
          meta: { title: 'Profile' },
          component: () => import('@/views/ProfileView.vue'),
        },
        {
          path: 'settings',
          name: 'settings',
          meta: { title: 'Settings' },
          component: () => import('@/views/SettingsView.vue'),
        },
      ],
    },
  ],
})

export default router
