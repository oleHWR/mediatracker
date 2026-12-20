<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, username } from './api.js'

const props = defineProps({ register: Boolean })
const router = useRouter()
const name = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

// login or registration
async function submit() {
  error.value = ''
  busy.value = true
  const fields = {
    username: name.value,
    password: password.value
  }

  try {
    if (props.register) {
      fields.email = email.value
      await api('/register', 'POST', fields)
      router.replace('/login?registered=1')
    } else {
      const data = await api('/login', 'POST', fields)
      username.value = data.username
      router.replace('/all')
    }
  } catch (err) {
    error.value = err.message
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
        <input v-model.trim="name" name="username" autocomplete="username" required>
      </label>
      <label v-if="register">
        Email
        <input v-model.trim="email" type="email" name="email" autocomplete="email"
               maxlength="120" required>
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
