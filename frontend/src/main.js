import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import 'bootstrap/dist/css/bootstrap.min.css'
import App from './App.vue'
import Report from './Report.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: Report },
    { path: '/issues/:id', component: Report },
    { path: '/:rest(.*)*', redirect: '/' }
  ]
})
createApp(App).use(createPinia()).use(router).mount('#app')
