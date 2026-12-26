<script setup>
import Reports from './Reports.vue'
import {onMounted, reactive, ref} from 'vue'
import {useSession} from './session'
import {useRouter} from 'vue-router'
const session=useSession(), router=useRouter()
const form=reactive({email:'',password:''}), busy=ref(true), error=ref('')
onMounted(async()=>{
  try{await session.load()}catch(e){if(e.response?.status!==401)error.value='Service unavailable. Try again.'}
  finally{busy.value=false}
})
async function signIn(){
  busy.value=true
  error.value=''
  try{await session.login(form)}catch{error.value='Unable to sign in. Check your account and try again.'}
  finally{form.password='';busy.value=false}
}
async function signOut(){
  try{await session.logout();error.value='';await router.replace('/')}
  catch{error.value='Unable to sign out. Refresh and try again.'}
}
</script>
<template>
  <header class="bg-white border-bottom"><div class="container d-flex justify-content-between py-3 align-items-center">
    <strong class="fs-4">CampusCare</strong>
    <button v-if="session.user" class="btn btn-outline-success" @click="signOut">Sign out</button>
  </div></header>
  <main class="container my-5">
    <p v-if="error" role="alert" class="alert alert-danger">{{error}}</p>
    <nav v-if="session.user" class="d-flex gap-3 mb-4" aria-label="Reports">
      <RouterLink v-if="session.user.role==='student'" to="/">Report an issue</RouterLink>
      <RouterLink to="/issues">{{session.user.role==='student' ? "My reports" : "Work orders"}}</RouterLink>
    </nav>
    <RouterView v-if="session.user && (session.user.role==='student' || $route.path!=='/')"/>
    <Reports v-else-if="session.user"/>
    <form v-else class="card p-4 mx-auto" style="max-width:460px" @submit.prevent="signIn">
      <h1>CampusCare sign in</h1><p>Report a campus issue or track repair work.</p>
      <label>Email<input v-model.trim="form.email" class="form-control mb-3" type="email" autocomplete="username" required></label>
      <label>Password<input v-model="form.password" class="form-control mb-3" type="password" autocomplete="current-password" required></label>
      <button class="btn btn-success" :disabled="busy">Sign in</button>
    </form>
  </main>
</template>
<style>body{background:#f2f7f5;color:#103d38}main.container{max-width:750px}.card{border-color:#d4e5de;border-radius:16px}h1{font-size:1.8rem;font-weight:700}label{display:block;margin-bottom:1rem}</style>
