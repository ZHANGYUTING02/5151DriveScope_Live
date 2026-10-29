<script setup lang="ts">
import { onMounted, ref } from 'vue'
import DriverDashboard from './DriverDashboard.vue'
import { workspaceApi } from '../../api'
import { authStore } from '../../stores/auth'

const data = ref<{ modules: string[]; organization: string }>()
const introductions = {
  DRIVER: ['Personal Workspace', 'Only your own images, videos, and analysis jobs are shown here.'],
  ENTERPRISE_ADMIN: ['Enterprise Workspace', 'View images, videos, and analysis jobs for your organization.'],
  RESEARCHER: ['Research Workspace', 'Use multi-view simulated scenes or uploaded content to run model analysis.'],
  REVIEWER: ['Review Workspace', 'View content that needs checking and its analysis results.'],
  ADMIN: ['System Administration', 'View global platform status.'],
}
onMounted(async () => { if (authStore.user?.role !== 'DRIVER') data.value = await workspaceApi.get() })
function modulePath(index: number): string {
  if (authStore.user?.role === 'DRIVER') return '/app/realtime'
  if (authStore.user?.role === 'ENTERPRISE_ADMIN') return ['/app/vehicles', '/app/assets', '/app/analysis'][index]
  if (authStore.user?.role === 'RESEARCHER') return ['/app/research-lab', '/app/assets', '/app/analysis'][index] || '/app/research-lab'
  if (authStore.user?.role === 'REVIEWER') return index === 0 ? '/app/review-workbench' : '/app/analysis'
  return index === 0 ? '/app/assets' : '/app/analysis'
}
</script>

<template>
  <DriverDashboard v-if="authStore.user?.role === 'DRIVER'" /><main v-else><section class="hero"><span class="eyebrow">WORKSPACE</span><h1>{{ introductions[(authStore.user?.role || 'DRIVER')][0] }}</h1><p>{{ introductions[(authStore.user?.role || 'DRIVER')][1] }}</p><span class="org">{{ data?.organization }}</span></section><section class="module-grid"><RouterLink v-for="(module, index) in data?.modules" :key="module" class="card module module-link" :to="modulePath(index)"><i>0{{ index + 1 }}</i><h2>{{ module }}</h2><p>Open</p></RouterLink></section></main>
</template>
