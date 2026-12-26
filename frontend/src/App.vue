<script setup>
import Reports from './Reports.vue'
import {startLive,connected,unread} from './live'
import {onMounted, reactive, ref, watch} from 'vue'
import {api,useSession} from './session'
import {useRouter} from 'vue-router'
const session=useSession(), router=useRouter()
watch(()=>session.user?.id,(account,old,cleanup)=>{
  if(account)cleanup(startLive(account))
})
const registering=ref(false), notice=ref('')
const form=reactive({email:'',password:'',remember:false}), busy=ref(true), error=ref('')
function switchMode(){
  registering.value=!registering.value
  error.value=notice.value=''
  form.password=form.password_confirmation=form.name=''
  form.remember=false
}
onMounted(async()=>{
  try{await session.load()}catch(e){if(e.response?.status!==401)error.value='Service unavailable. Try again.'}
  finally{busy.value=false}
})
async function signIn(){
  busy.value=true
  error.value=''
  notice.value=''
  try{
    const {name,email,password,password_confirmation,remember}=form
    if(registering.value){
      await api.get('/sanctum/csrf-cookie')
      await api.post('/api/v1/register',{name,email,password,password_confirmation})
      switchMode()
      notice.value='Registration received. An administrator must approve your account before you can sign in.'
    }else await session.login({email,password,remember})
  }catch(e){
    error.value=e.response?.data?.errors ? Object.values(e.response.data.errors).flat().join(' ') :
      registering.value?'Registration failed. Please try again.':'Unable to sign in. Check your credentials and account approval.'
  }
  finally{form.password=form.password_confirmation='';busy.value=false}
}
async function signOut(){
  try{await session.logout();form.email='';form.remember=false;error.value='';await router.replace('/')}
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
    <nav v-if="session.user" class="d-flex flex-wrap gap-3 mb-4" aria-label="Reports">
      <RouterLink v-if="session.user.role==='student'" to="/">Report an issue</RouterLink>
      <RouterLink to="/issues">{{session.user.role==='student' ? "My reports" : "Work orders"}}</RouterLink>
      <RouterLink v-if="session.user.role!=='student'" to="/dashboard">Dashboard</RouterLink>
      <RouterLink v-if="session.user.role==='admin'" to="/operations">Administration</RouterLink>
      <RouterLink to="/notifications">Notifications <span class="badge text-bg-success" aria-live="polite">{{unread}}</span></RouterLink>
      <span class="small align-self-center" :class="connected?'text-success':'text-secondary'">{{connected?'Live updates on':'Live updates offline'}}</span>
      <RouterLink to="/profile">My profile</RouterLink>
      <RouterLink v-if="session.user.role==='admin'" to="/students">Student accounts</RouterLink>
      <RouterLink v-if="session.user.role==='admin'" to="/directory">Service directory</RouterLink>
    </nav>
    <RouterView v-if="session.user && (session.user.role==='student' || $route.path!=='/')"/>
    <Reports v-else-if="session.user"/>
    <form v-else class="card p-4 mx-auto" style="max-width:460px" @submit.prevent="signIn">
      <h1>{{registering?'Create a student account':'CampusCare sign in'}}</h1>
      <p v-if="notice" role="status" class="alert alert-success">{{notice}}</p>
      <p v-else>{{registering?'Student accounts require administrator approval.':'Report a campus issue or track repair work.'}}</p>
      <label v-if="registering">Full name<input v-model.trim="form.name" class="form-control" autocomplete="name" maxlength="100" required></label>
      <label>Email<input v-model.trim="form.email" class="form-control mb-3" type="email" autocomplete="username" required></label>
      <label>Password<input v-model="form.password" class="form-control mb-3" type="password" :autocomplete="registering?'new-password':'current-password'" :minlength="registering?12:1" required></label>
      <template v-if="registering">
        <small class="mb-2">Use at least 12 characters and no more than 72 bytes.</small>
        <label>Confirm password<input v-model="form.password_confirmation" type="password" autocomplete="new-password" class="form-control" required></label>
      </template>
      <label v-else><input v-model="form.remember" type="checkbox" class="form-check-input"> Remember me on this device</label>
      <button class="btn btn-success" :disabled="busy">{{registering?'Submit registration':'Sign in'}}</button>
      <button type="button" class="btn btn-link mt-2" :disabled="busy" @click="switchMode">{{registering?'Back to sign in':'Create a student account'}}</button>
    </form>
  </main>
</template>
<style>body{background:#f2f7f5;color:#103d38}main.container{max-width:750px}.card{border-color:#d4e5de;border-radius:16px}h1{font-size:1.8rem;font-weight:700}label{display:block;margin-bottom:1rem}</style>
