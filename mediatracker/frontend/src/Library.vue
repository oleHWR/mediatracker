<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()
const username = localStorage.getItem('username')

function logout() {
  localStorage.removeItem('username')
  localStorage.removeItem('isAuthenticated')
  router.replace('/login')
}
</script>

<template>
  <div class="user">
    <span>Hi, {{ username }}</span>
    <button @click="logout">Log out</button>
  </div>
  <nav>
    <RouterLink to="/currentlywatching">Currently watching</RouterLink>
    <RouterLink to="/all">All</RouterLink>
  </nav>
  <p v-if="$route.path === '/all'">Your library is empty.</p>
  <p v-else>You aren't watching any movies or series yet.</p>
</template>
