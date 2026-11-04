import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { authStore, restoreSession } from './stores/auth'

const routes: RouteRecordRaw[] = [
  { path: '/login', name: 'Login', component: () => import('./views/Login.vue'), meta: { guest: true } },
  {
    path: '/app', component: () => import('./components/Layout.vue'), meta: { requiresAuth: true },
    children: [
      { path: '', name: 'Workspace', component: () => import('./views/client/Workspace.vue') },
      { path: 'realtime', component: () => import('./views/client/RealtimeFast.vue') },
      { path: 'dataset', component: () => import('./views/client/Dataset.vue') },
      { path: 'reviews', component: () => import('./views/client/Reviews.vue') },
      { path: 'review-workbench', component: () => import('./views/client/ReviewWorkbench.vue'), meta: { roles: ['REVIEWER'] } },
      { path: 'research-lab', component: () => import('./views/client/ResearchLab.vue'), meta: { roles: ['RESEARCHER'] } },
      { path: 'organization', component: () => import('./views/client/Organization.vue'), meta: { roles: ['ADMIN','ENTERPRISE_ADMIN'] } },
      { path: 'assets', name: 'Assets', component: () => import('./views/client/Assets.vue') },
      { path: 'vehicles', name: 'Vehicles', component: () => import('./views/client/Vehicles.vue') },
      { path: 'analysis', name: 'Analysis', component: () => import('./views/client/Analysis.vue') },
    ],
  },
  {
    path: '/admin', component: () => import('./components/Layout.vue'), meta: { requiresAuth: true, roles: ['ADMIN'] },
    children: [
      { path: '', name: 'AdminDashboard', component: () => import('./views/admin/Dashboard.vue') },
      { path: 'llm', component: () => import('./views/admin/LlmSettings.vue') },
      { path: 'users', name: 'AdminUsers', component: () => import('./views/admin/Users.vue') },
      { path: 'assets', name: 'AdminAssets', component: () => import('./views/client/Assets.vue') },
      { path: 'analysis', name: 'AdminAnalysis', component: () => import('./views/client/Analysis.vue') },
      { path: 'role/:role', name: 'AdminRoleWorkspace', component: () => import('./views/admin/RoleWorkspace.vue') },
    ],
  },
  { path: '/', redirect: '/app' },
  { path: '/:pathMatch(.*)*', redirect: '/app' },
]

const router = createRouter({ history: createWebHistory(), routes })
router.beforeEach(async (to) => {
  if (!authStore.ready) await restoreSession()
  if (to.meta.requiresAuth && !authStore.user) return { name: 'Login', query: { redirect: to.fullPath } }
  const roles = to.meta.roles as string[] | undefined
  if (roles && authStore.user && !roles.includes(authStore.user.role)) return '/app'
  if (to.meta.guest && authStore.user) return authStore.user.role === 'ADMIN' ? '/admin' : '/app'
  return true
})

export default router
