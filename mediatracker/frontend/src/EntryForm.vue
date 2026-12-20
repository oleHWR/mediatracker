<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, statuses } from './api.js'

const props = defineProps({ id: String })
const router = useRouter()
const entry = ref({
  title: '',
  type: 'Series',
  status: 'Plan to Watch',
  watched: 0,
  total: '',
  score: null
})
const loading = ref(Boolean(props.id))
const saving = ref(false)
const error = ref('')

// saved values for editing
async function loadEntry() {
  if (!props.id) {
    return
  }

  try {
    const data = await api('/entries/' + props.id)
    delete data.id
    entry.value = data
    loading.value = false
  } catch (err) {
    error.value = err.message
  }
}

onMounted(loadEntry)

// one episode for movies
function changeType() {
  if (entry.value.type === 'Movie') {
    entry.value.total = 1
    entry.value.watched = Math.min(entry.value.watched, 1)
  }
}

// add or update an entry
async function save() {
  if (!entry.value.title) {
    error.value = 'Enter a title.'
    return
  }
  if (entry.value.score === '') {
    entry.value.score = null
  }

  saving.value = true
  error.value = ''
  try {
    let result
    if (props.id) {
      result = await api('/entries/' + props.id, 'PATCH', entry.value)
    } else {
      result = await api('/entries', 'POST', entry.value)
    }

    router.replace('/entries/' + result.id)
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="entry">
    <h2>{{ id ? 'Edit media' : 'Add media' }}</h2>
    <p v-if="loading && !error">Loading…</p>
    <form v-if="!loading" @submit.prevent="save">
      <label>
        Title
        <input v-model.trim="entry.title" maxlength="200" required>
      </label>
      <div class="pair">
        <label>
          Type
          <select v-model="entry.type" @change="changeType">
            <option>Series</option>
            <option>Movie</option>
            <option>Anime</option>
          </select>
        </label>
        <label>
          Status
          <select v-model="entry.status">
            <option v-for="status in statuses" :key="status">{{ status }}</option>
          </select>
        </label>
      </div>
      <div class="pair">
        <label>
          Watched episodes
          <input v-model.number="entry.watched" type="number" min="0"
                 :max="Math.min(entry.total || 9999, 9999)" required>
        </label>
        <label>
          Total episodes
          <input v-model.number="entry.total" type="number" min="1" max="9999"
                 :readonly="entry.type === 'Movie'" required>
        </label>
      </div>
      <label>
        Score (1–10, optional)
        <input v-model.number="entry.score" type="number" min="1" max="10">
      </label>
      <div class="actions">
        <button :disabled="saving">{{ id ? 'Save changes' : 'Add media' }}</button>
        <RouterLink :to="id ? '/entries/' + id : '/all'">Cancel</RouterLink>
      </div>
    </form>
    <p v-if="error" role="alert">{{ error }}</p>
  </section>
</template>
