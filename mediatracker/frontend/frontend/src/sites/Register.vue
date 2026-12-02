<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const email = ref('')
const username = ref('')
const password = ref('')

const message = ref('')
const isError = ref(false)

// Creates a new user account and redirects to the login page
const handleRegister = async () => {
  message.value = ''
  try {
    const response = await fetch('http://localhost:5000/api/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: email.value,
        username: username.value,
        password: password.value
      })
    })

    const data = await response.json()

    if (response.ok && data.success) {
      isError.value = false
      message.value = 'Successfully registered! Redirecting...'
      setTimeout(() => {
        router.push('/login')
      }, 1500)
    } else {
      isError.value = true
      message.value = data.message || 'Registration failed'
    }
  } catch (error) {
    isError.value = true
    message.value = 'Server not reachable!'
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

      <div class="register-box">
        <h2>Register</h2>
        <form @submit.prevent="handleRegister">
          <div class="input-group">
            <label>E-Mail:</label>
            <input type="email" v-model="email" required />
          </div>
          <div class="input-group">
            <label>Username:</label>
            <input type="text" v-model="username" required />
          </div>
          <div class="input-group">
            <label>Password:</label>
            <input type="password" v-model="password" required />
          </div>
          <button type="submit">Create Account</button>
        </form>
        <p v-if="message" :class="isError ? 'error' : 'success'">{{ message }}</p>

        <div class="link-box">
          <p>Already have an account? <router-link to="/login">Login!</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>