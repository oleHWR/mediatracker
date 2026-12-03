import { createRouter, createWebHistory } from 'vue-router'
import Login from '../sites/Login.vue'
import Register from '../sites/Register.vue'
import AllMedia from '../sites/All.vue'
import CurrentlyWatching from '../sites/CurrentlyWatching.vue'

const router = createRouter({
    history: createWebHistory(),
    routes: [
        {
            path: '/',
            redirect: '/login' // Startet automatisch auf /login
        },
        {
            path: '/login',
            component: Login
        },
        {
            path: '/register',
            component: Register
        },
        {
            path: '/currentlywatching',
            component: CurrentlyWatching,
            meta: { requiresAuth: true }
        },
        {
            path: '/all',
            component: AllMedia,
            meta: { requiresAuth: true }
        },
    ]
})

router.beforeEach((to, from, next) => {
    const requiresAuth = to.matched.some(record => record.meta.requiresAuth)

    const isLoggedIn = localStorage.getItem('isAuthenticated') === 'true'

    if (requiresAuth && !isLoggedIn) {
        next('/login')
    } else {
        next()
    }
})

export default router