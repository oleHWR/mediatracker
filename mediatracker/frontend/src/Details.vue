<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from './api.js'

const props = defineProps({ id: String })
const router = useRouter()
const entry = ref(null)
const error = ref('')
const deleting = ref(false)

// entry details by id
async function loadEntry() {
  try {
    entry.value = await api('/entries/' + props.id)
  } catch (err) {
    error.value = err.message
  }
}

onMounted(loadEntry)

// delete after confirmation
async function removeEntry() {
  const confirmed = window.confirm('Delete "' + entry.value.title + '" from your library?')
  if (!confirmed) {
    return
  }

  deleting.value = true
  try {
    await api('/entries/' + props.id, 'DELETE')
    router.replace('/all')
  } catch (err) {
    error.value = err.message
    deleting.value = false
  }
}
</script>

<template>
  <p v-if="error" role="alert">{{ error }}</p>
  <p v-else-if="!entry">Loading…</p>
  <section v-if="entry" class="entry">
    <h2>{{ entry.title }}</h2>
    <dl>
      <dt>Type</dt><dd>{{ entry.type }}</dd>
      <dt>Status</dt><dd>{{ entry.status }}</dd>
      <dt>Progress</dt><dd>{{ entry.watched }} / {{ entry.total }}</dd>
      <dt>Score</dt><dd>{{ entry.score ? entry.score + ' / 10' : 'Unrated' }}</dd>
    </dl>
    <div class="actions">
      <RouterLink class="button" to="/all">Done</RouterLink>
      <RouterLink :to="'/entries/' + id + '/edit'">Edit</RouterLink>
      <button class="link delete" :disabled="deleting" @click="removeEntry">Delete</button>
    </div>
  </section>
</template>
