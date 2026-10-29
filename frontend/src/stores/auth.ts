import { computed, reactive } from 'vue'
import { authApi } from '../api'
import { request } from '../api/request'
import type { User } from '../types'

export const authStore = reactive<{ user: User | null; ready: boolean }>({ user: null, ready: false })
export const isAdministrator = computed(() => authStore.user?.role === 'ADMIN')

export async function restoreSession(): Promise<void> {
  if (!localStorage.getItem('token')) { authStore.ready = true; return }
  try { authStore.user = await authApi.me() }
  catch { localStorage.removeItem('token') }
  finally { authStore.ready = true }
}

export async function login(username: string, password: string): Promise<User> {
  const response = await authApi.login(username, password)
  localStorage.setItem('token', response.token)
  authStore.user = response.user
  return response.user
}

export async function logout(): Promise<void> { try { await request('/auth/logout',{method:'POST'}) } finally { localStorage.removeItem('token'); authStore.user = null } }
