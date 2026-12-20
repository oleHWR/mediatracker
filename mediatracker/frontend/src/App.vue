<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api, username, statuses } from './api.js'

const router = useRouter()
const error = ref('')

// redirect after logout or session expiry
function checkSession(name) {
  if (!name) {
    router.replace('/login')
  }
}

watch(username, checkSession)

// logout on server and in browser
async function logout() {
  error.value = ''
  try {
    await api('/logout', 'POST')
    username.value = null
  } catch (err) {
    error.value = err.message
  }
}
</script>

<template>
  <header>
    <h1>MediaTracker</h1>
  </header>
  <main>
    <template v-if="username">
      <div class="row">
        <span>Hi, {{ username }}</span>
        <button class="link" @click="logout">Log out</button>
      </div>
      <p v-if="error" role="alert">{{ error }}</p>
      <nav aria-label="Library">
        <RouterLink to="/all">All</RouterLink>
        <RouterLink v-for="(label, path) in statuses" :key="path" :to="path">
          {{ label }}
        </RouterLink>
      </nav>
    </template>
    <RouterView :key="$route.path" />
  </main>
</template>
