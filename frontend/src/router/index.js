import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import Directory from '../views/Directory.vue'
import Inbox from '../views/Inbox.vue'
import NotFound from '../views/NotFound.vue'
import Operations from '../views/Operations.vue'
import Profile from '../views/Profile.vue'
import Report from '../views/Report.vue'
import Reports from '../views/Reports.vue'
import Students from '../views/Students.vue'

// meta.roles limits a page to those roles. A page without it is open to every signed-in account.
// This only decides what to show. The API authorizes every request on its own.
const team = { roles: ['staff', 'admin'] }
const admin = { roles: ['admin'] }

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: Report },
    { path: '/issues', component: Reports },
    { path: '/followed', component: Reports, meta: { followed: true } },
    { path: '/issues/:id', component: Report },
    { path: '/notifications', component: Inbox },
    { path: '/profile', component: Profile },
    { path: '/dashboard', component: Dashboard, meta: team },
    { path: '/operations', component: Operations, meta: admin },
    { path: '/students', component: Students, meta: admin },
    { path: '/directory', component: Directory, meta: admin },
    { path: '/:rest(.*)*', component: NotFound },
  ],
})

export function canOpen(route, role) {
  return !route.meta.roles || route.meta.roles.includes(role)
}
