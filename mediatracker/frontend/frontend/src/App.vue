<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const username = ref(localStorage.getItem('username') ?? '')

// Synchronizes the username with local storage whenever the route changes
watch(() => route.path, () => {
  username.value = localStorage.getItem('username') ?? ''
})

// Logs the user out and redirects them to the login page after confirmation
const logout = () => {
  if (!window.confirm('Do you really want to log out?')) {
    return
  }

  localStorage.removeItem('token')
  sessionStorage.removeItem('token')
  localStorage.removeItem('username')
  localStorage.removeItem('isAuthenticated')
  username.value = ''
  router.replace('/login')
}
</script>

<template>
  <header class="top-bar">
    <span class="animated-title">MediaTracker</span>
    <span
      v-if="(route.path === '/currentlywatching' || route.path === '/all') && username"
      class="welcome-message"
    >
      Hi, {{ username }}
    </span>
    <button
      v-if="route.path === '/currentlywatching' || route.path === '/all'"
      type="button"
      class="logout-button"
      @click="logout"
    >
      Logout
    </button>
  </header>
  <nav
    v-if="route.path === '/currentlywatching' || route.path === '/all'"
    class="tab-navigation"
  >
    <router-link to="/currentlywatching" class="tab-link">Currently Watching</router-link>
    <router-link to="/all" class="tab-link">All</router-link>
    <!-- #TODO: more tabs -->
  </nav>
  <RouterView />
  <footer class="footer-container">
    <p>&copy; 2026 MediaTracker. All rights reserved.</p>
  </footer>
</template>
