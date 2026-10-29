<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { adminApi } from '../../api'
const overview = ref<Record<string, number | string>>({})
onMounted(async () => { overview.value = await adminApi.overview() })
</script>

<template><main><div class="page-head"><span class="eyebrow">GLOBAL ADMINISTRATION</span><h1>System Overview</h1><p>Administrators can view all users, images, videos, analysis jobs, and role workspaces.</p></div><section class="stat-grid"><article v-for="(value, key) in overview" :key="key" class="card"><span>{{ key }}</span><b>{{ value }}</b></article></section><section class="card boundary"><b>Admin Privileges</b><p>Admins have a global view; other accounts only see personal or organization content.</p></section></main></template>
