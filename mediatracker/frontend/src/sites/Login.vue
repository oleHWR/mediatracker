<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const name = ref('') //username or email
const password = ref('')

const errorMessage = ref('')

// Authenticates the user and redirects them to the watchlist page if successful, otherwise displays an error message
const handleLogin = async () => {
  errorMessage.value = ''
  const isEmail = name.value.includes('@')
  try {
    const response = await fetch('http://localhost:5000/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: isEmail ? name.value : '',
        username: !isEmail ? name.value : '',
        password: password.value
      })
    })

    const data = await response.json()

    if (response.ok && data.success) {
      localStorage.setItem('username', data.username)
      localStorage.setItem('isAuthenticated', 'true')
      router.replace('/currentlywatching')
    } else {
      errorMessage.value = 'Invalid credentials!'
    }
  } catch (error) {
    errorMessage.value = 'Server not reachable!'
  }
}
</script>

<template>
  <div class="container">
    <div class="login-wrapper">
      <div class="header-container">
        <h1>Welcome to MediaTracker,</h1>
        <p>manage your series and movies!</p>
      </div>

    <div class="login-box">
      <h2>Login</h2>
      <form @submit.prevent="handleLogin">
        <div class="input-group">
          <label>Username or Email:</label>
          <input type="text" v-model="name" required />
        </div>
        <div class="input-group">
          <label>Password:</label>
          <input type="password" v-model="password" required />
        </div>
        <button type="submit">Login</button>
      </form>
      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
      <div class="link-box">
        <p>New? <router-link to="/register">Register here!</router-link></p>
      </div>
      </div>
    </div>
  </div>
</template>