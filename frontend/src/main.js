import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import 'bootstrap/dist/css/bootstrap.min.css'
import App from './App.vue'
import Report from './Report.vue'
import Reports from './Reports.vue'

import Profile from './Profile.vue'
import Students from './Students.vue'

import Directory from './Directory.vue'
import Inbox from './Inbox.vue'
const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/notifications', component: Inbox },
    { path: '/directory', component: Directory },
    { path: '/profile', component: Profile },
    { path: '/students', component: Students },
    { path: '/', component: Report },
    { path: '/issues', component: Reports },
    { path: '/issues/:id', component: Report },
    { path: '/:rest(.*)*', redirect: '/' }
  ]
})
createApp(App).use(createPinia()).use(router).mount('#app')
