<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const props = defineProps({ register: Boolean })
const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  const url = props.register ? '/api/register' : '/api/login'
  const fields = { username: username.value, password: password.value }
  if (props.register) fields.email = email.value

  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(fields)
    })
    const data = await response.json()

    if (!response.ok) {
      error.value = data.message
    } else if (props.register) {
      router.replace('/login?registered=1')
    } else {
      localStorage.setItem('username', data.username)
      router.replace('/currentlywatching')
    }
  } catch {
    error.value = 'Could not reach the server. Please try again.'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="account">
    <h2>{{ register ? 'Create account' : 'Log in' }}</h2>
    <p v-if="$route.query.registered && !register" role="status">Account created. You can now log in.</p>
    <form @submit.prevent="submit">
      <label>
        {{ register ? 'Username' : 'Username or email' }}
        <input v-model.trim="username" name="username" autocomplete="username" required>
      </label>
      <label v-if="register">
        Email
        <input v-model.trim="email" type="email" name="email" autocomplete="email" required>
      </label>
      <label>
        Password
        <input v-model="password" type="password" name="password"
               :autocomplete="register ? 'new-password' : 'current-password'" required>
      </label>
      <p v-if="error" role="alert">{{ error }}</p>
      <button :disabled="busy">{{ register ? 'Create account' : 'Log in' }}</button>
    </form>
    <p v-if="register">Already have an account? <RouterLink to="/login">Log in</RouterLink></p>
    <p v-else>New to MediaTracker? <RouterLink to="/register">Create an account</RouterLink></p>
  </section>
</template>
