<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
const route = useRoute()
const pages = {
  DRIVER: { title: 'Driver View', description: 'Drivers manage only their uploaded images, videos, and their own analysis jobs.', items: ['Personal Workspace', 'My Images and Videos', 'My Analysis Jobs'] },
  ENTERPRISE_ADMIN: { title: 'Enterprise View', description: 'Enterprise users view images, videos, and analysis jobs for your organization.', items: ['Enterprise Workspace', 'Enterprise Images and Videos', 'Enterprise Analysis Jobs'] },
  RESEARCHER: { title: 'Researcher View', description: 'Researchers use simulated scenes or uploaded test content to run models.', items: ['Research Workspace', 'Simulated Scenes and Test Data', 'Model Analysis Jobs'] },
  REVIEWER: { title: 'Reviewer View', description: 'Reviewers inspect content that needs checking and its analysis results.', items: ['Review Workspace', 'Pending Review Content', 'Analysis Review'] },
}
const page = computed(() => pages[route.params.role as keyof typeof pages] || pages.DRIVER)
</script>

<template><main><div class="page-head"><span class="eyebrow">ADMIN ROLE VIEW</span><h1>{{ page.title }}</h1><p>{{ page.description }}</p></div><section class="module-grid"><article v-for="(item, index) in page.items" :key="item" class="card module"><i>0{{ index + 1 }}</i><h2>{{ item }}</h2><p>Admins can view this role workspace and its operation scope.</p></article></section><section class="card boundary"><b>Admin View Mode</b><p>Admins retain global data access and are not switched into a regular account.</p><RouterLink to="/admin/assets">View all images and videos →</RouterLink><RouterLink to="/admin/analysis">View all analysis jobs →</RouterLink></section></main></template>
