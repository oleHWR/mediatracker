<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { api, statuses } from './api.js'

const route = useRoute()
const status = statuses[route.path]
const entries = ref([])
const loading = ref(true)
const error = ref('')
const showBurger = ref(false)

// library filter for the current tab
async function loadEntries() {
  try {
    const allEntries = await api('/entries')
    if (!status) {
      entries.value = allEntries
      return
    }

    for (const entry of allEntries) {
      if (entry.status === status) {
        entries.value.push(entry)
      }
    }
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

onMounted(loadEntries)
</script>

<template>
  <div class="row">
    <h2>{{ status || 'All' }}</h2>
    <RouterLink class="button" to="/entries/new">Add media</RouterLink>
  </div>
  <p v-if="error" role="alert">{{ error }}</p>
  <p v-else-if="loading">Loading…</p>
  <p v-else-if="!entries.length">
    {{ status ? 'No entries with this status.' : 'Your library is empty. Add a movie, series, or anime to get started.' }}
  </p>
  <div v-else class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Title</th>
          <th>Type</th>
          <th>Status</th>
          <th>Progress</th>
          <th>Score</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="entry in entries" :key="entry.id">
          <td><RouterLink :to="'/entries/' + entry.id">{{ entry.title }}</RouterLink></td>
          <td>{{ entry.type }}</td>
          <td>{{ entry.status }}</td>
          <td>{{ entry.watched }} / {{ entry.total }}</td>
          <td>{{ entry.score ?? '—' }}</td>
          <td><RouterLink :to="'/entries/' + entry.id + '/edit'">Edit</RouterLink></td>
        </tr>
      </tbody>
    </table>
  </div>
  <div class="easter-egg">
    <button v-if="!showBurger" aria-label="Surprise" @click="showBurger = true">?</button>
    <div v-else>
      borgor
      <img src="./easter_egg/borgor.gif" width="160" alt="">
    </div>
  </div>
</template>
