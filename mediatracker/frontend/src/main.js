import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import Account from './Account.vue'
import Library from './Library.vue'
import './style.css'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/currentlywatching' },
    { path: '/login', component: Account },
    { path: '/register', component: Account, props: { register: true } },
    { path: '/currentlywatching', component: Library, meta: { requiresLogin: true } },
    { path: '/all', component: Library, meta: { requiresLogin: true } }
  ]
})

router.beforeEach(to => {
  const username = localStorage.getItem('username')
  if (to.meta.requiresLogin && !username) return '/login'
  if (username && (to.path === '/login' || to.path === '/register')) return '/currentlywatching'
})

createApp(App).use(router).mount('#app')
