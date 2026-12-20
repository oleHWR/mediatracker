import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import Account from './Account.vue'
import Library from './Library.vue'
import EntryForm from './EntryForm.vue'
import Details from './Details.vue'
import { api, username, statuses } from './api.js'
import './style.css'

const routes = [
  { path: '/', redirect: '/all' },
  { path: '/login', component: Account },
  { path: '/register', component: Account, props: { register: true } },
  { path: '/all', component: Library },
  { path: '/entries/new', component: EntryForm },
  { path: '/entries/:id', component: Details, props: true },
  { path: '/entries/:id/edit', component: EntryForm, props: true },
  { path: '/:pathMatch(.*)*', redirect: '/all' }
]

// one library page per status
for (const path in statuses) {
  routes.push({ path: path, component: Library })
}

const router = createRouter({
  history: createWebHistory(),
  routes: routes
})

// login check before navigation
function checkLogin(to) {
  const accountPage = to.path === '/login' || to.path === '/register'

  if (!username.value && !accountPage) {
    return '/login'
  }
  if (username.value && accountPage) {
    return '/all'
  }
}

router.beforeEach(checkLogin)

// session check on page load
async function start() {
  try {
    const session = await api('/session')
    username.value = session.username
  } catch {
    username.value = null
  }
  createApp(App).use(router).mount('#app')
}

start()
