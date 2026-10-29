<script setup lang="ts">
withDefaults(defineProps<{ name?: string; size?: number }>(), { name: 'grid', size: 20 })
const paths: Record<string, string> = {
 home: 'm3 10 9-7 9 7M5 9v12h5v-7h4v7h5V9',
 play: 'm8 4 12 8-12 8Z',
 clock: 'M12 8v5l3 2M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
 car: 'm5 6-2 8v6h3v-3h12v3h3v-6l-2-8ZM3 12h18M7 15h1m8 0h1',
 grid: 'M3 3h7v7H3Zm11 0h7v7h-7ZM3 14h7v7H3Zm11 0h7v7h-7Z',
 shield: 'm12 2 9 4v6c0 5-9 10-9 10S3 17 3 12V6ZM8 12l3 3 5-6',
 users: 'M16 21v-3a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v3m20 0v-3a4 4 0 0 0-4-4M13 6a4 4 0 1 1-8 0 4 4 0 0 1 8 0m4-3a4 4 0 0 1 0 8',
 bell: 'M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4',
 upload: 'M12 16V3m-5 5 5-5 5 5M3 15v6h18v-6',
 image: 'M3 3h18v18H3Zm0 14 6-6 5 5 3-3 4 4M16 7h.01',
 alert: 'm12 3 10 18H2ZM12 9v5m0 3v.1',
 bolt: 'm13 2-9 12h7l-1 8 10-13h-7Z',
 arrow: 'M4 12h16m-6-6 6 6-6 6',
 info: 'M12 11v6m0-10v.1M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
 logout: 'M9 3H3v18h6m5-5 4-4-4-4M8 12h13',
 settings: 'M4 6h16M4 12h16M4 18h16M8 3v6m8 0v6m-6 0v6',
}
</script>
<template><svg :width="size" :height="size" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path :d="paths[name] || paths.grid" /></svg></template>
