import { ref } from 'vue'

export const username = ref(null)

export const statuses = {
  '/plantowatch': 'Plan to Watch',
  '/currentlywatching': 'Watching',
  '/onhold': 'On Hold',
  '/dropped': 'Dropped',
  '/completed': 'Completed'
}

// shared request and error handling
export async function api(path, method = 'GET', fields) {
  const options = { method: method }
  if (fields) {
    options.headers = { 'Content-Type': 'application/json' }
    options.body = JSON.stringify(fields)
  }

  let response
  try {
    response = await fetch('/api' + path, options)
  } catch {
    throw new Error('Could not reach the server. Please try again.')
  }

  if (response.status === 204) {
    return
  }
  if (response.status === 401) {
    username.value = null
  }

  const contentType = response.headers.get('Content-Type')
  if (!contentType || !contentType.includes('application/json')) {
    throw new Error('HTTP ' + response.status + ': Expected a JSON response.')
  }

  const data = await response.json()
  if (!response.ok) {
    throw new Error('HTTP ' + response.status + ': ' + data.message)
  }
  return data
}
