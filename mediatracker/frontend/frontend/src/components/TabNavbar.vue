<script setup lang="ts">
defineProps<{
  currentTab: string
}>()

const emit = defineEmits<{
  (e: 'update:currentTab', tab: string): void
}>()
</script>

<template>
  <nav class="tab-navigation">
    <button
        :class="{ active: currentTab === 'home' }"
        @click="emit('update:currentTab', 'home')"
    >
      Home
    </button>
    <button
        :class="{ active: currentTab === 'all' }"
        @click="emit('update:currentTab', 'all')"
    >
      All
    </button>
    <button
        :class="{ active: currentTab === 'watchlist' }"
        @click="emit('update:currentTab', 'watchlist')"
    >
      Watchlist
    </button>
  </nav>
</template>