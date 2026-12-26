<script setup>
import Reports from './Reports.vue'
import { startLive, connected, unread } from './live'
import { nextTick, onMounted, reactive, ref, watch } from 'vue'
import { api, useSession } from './session'
import { useRouter } from 'vue-router'
const session = useSession(),
  router = useRouter()
watch(
  () => session.user?.id,
  (account, old, cleanup) => {
    if (account) cleanup(startLive(account))
  },
)
watch([() => router.currentRoute.value.path, () => session.user?.id], async () => {
  await nextTick()
  document.title =
    (document.querySelector('h1')?.textContent || 'Campus services') + ' | CampusCare'
  if (session.user) document.getElementById('content')?.focus()
})
function focusContent() {
  document.getElementById('content')?.focus()
}
const registering = ref(false),
  notice = ref('')
const form = reactive({ email: '', password: '', remember: false }),
  busy = ref(true),
  error = ref('')
function switchMode() {
  registering.value = !registering.value
  error.value = notice.value = ''
  form.password = form.password_confirmation = form.name = ''
  form.remember = false
}
onMounted(async () => {
  try {
    await session.load()
  } catch (e) {
    if (e.response?.status !== 401) error.value = 'Service unavailable. Try again.'
  } finally {
    busy.value = false
  }
})
async function signIn() {
  busy.value = true
  error.value = ''
  notice.value = ''
  try {
    const { name, email, password, password_confirmation, remember } = form
    if (registering.value) {
      await api.get('/sanctum/csrf-cookie')
      await api.post('/api/v1/register', { name, email, password, password_confirmation })
      switchMode()
      notice.value =
        'Registration received. An administrator must approve your account before you can sign in.'
    } else await session.login({ email, password, remember })
  } catch (e) {
    error.value = e.response?.data?.errors
      ? Object.values(e.response.data.errors).flat().join(' ')
      : registering.value
        ? 'Registration failed. Please try again.'
        : 'Unable to sign in. Check your credentials and account approval.'
  } finally {
    form.password = form.password_confirmation = ''
    busy.value = false
  }
}
async function signOut() {
  try {
    await session.logout()
    form.email = ''
    form.remember = false
    error.value = ''
    await router.replace('/')
  } catch {
    error.value = 'Unable to sign out. Refresh and try again.'
  }
}
</script>
<template>
  <a class="visually-hidden-focusable skip" href="#content" @click.prevent="focusContent"
    >Skip to content</a
  >
  <header class="bg-white border-bottom">
    <div class="container d-flex justify-content-between py-3 align-items-center">
      <strong class="brand"
        ><svg aria-hidden="true" viewBox="0 0 40 40" width="38" height="38">
          <rect width="40" height="40" rx="12" fill="#07594f" />
          <path
            d="M7 17L20 9L33 17M11 20V30H29V20M20 19V27M16 23H24"
            fill="none"
            stroke="white"
            stroke-width="3"
          /></svg
        >CampusCare</strong
      >
      <button v-if="session.user" class="btn btn-outline-success" @click="signOut">Sign out</button>
    </div>
  </header>
  <div class="container workspace" :class="{ 'workspace--guest': !session.user }">
    <p v-if="error" role="alert" class="alert alert-danger">{{ error }}</p>
    <nav v-if="session.user" class="workspace__nav" aria-label="Reports">
      <RouterLink class="workspace__link" v-if="session.user.role === 'student'" to="/"
        >Report an issue</RouterLink
      >
      <RouterLink class="workspace__link" to="/issues">{{
        session.user.role === 'student' ? 'My reports' : 'Work orders'
      }}</RouterLink>
      <RouterLink class="workspace__link" v-if="session.user.role !== 'student'" to="/dashboard"
        >Dashboard</RouterLink
      >
      <RouterLink class="workspace__link" v-if="session.user.role === 'admin'" to="/operations"
        >Administration</RouterLink
      >
      <RouterLink class="workspace__link" to="/notifications"
        >Notifications
        <span class="badge text-bg-success" aria-live="polite">{{ unread }}</span></RouterLink
      >
      <span
        class="workspace__live small align-self-center"
        :class="connected ? 'text-success' : 'text-secondary'"
        >{{ connected ? 'Live updates on' : 'Live updates offline' }}</span
      >
      <RouterLink class="workspace__link" to="/profile">My profile</RouterLink>
      <RouterLink class="workspace__link" v-if="session.user.role === 'admin'" to="/students"
        >Student accounts</RouterLink
      >
      <RouterLink class="workspace__link" v-if="session.user.role === 'admin'" to="/directory"
        >Service directory</RouterLink
      >
    </nav>
    <aside v-else class="workspace__welcome">
      <strong>Campus maintenance</strong>
      <h2>See an issue?<br />Let us know.</h2>
      <p>Share the location, add a photo and follow the repair from start to finish.</p>
      <svg aria-hidden="true" viewBox="0 0 440 172">
        <circle cx="330" cy="58" r="49" fill="#ffca72" />
        <path fill="#439689" d="M0 149Q90 64 202 129Q320 67 440 116V172H0Z" />
        <path fill="#d8eee4" d="M68 164V82H321V164Z" />
        <path
          stroke="#175855"
          stroke-width="17"
          stroke-dasharray="11 12"
          d="M80 105H310M80 135H310"
        />
        <path fill="#ffefca" d="M130 164V66L194 26L258 66V164Z" />
        <path stroke="#123c3b" fill="none" stroke-width="8" d="M120 69L194 22L268 69M148 84H240" />
        <path
          fill="#175855"
          d="M154 95H165V153H154ZM223 95H234V153H223ZM178 164V119A16 16 0 0 1 210 119V164Z"
        />
        <circle cx="194" cy="59" r="11" fill="#de9144" />
        <path
          fill="#093935"
          d="M0 172V145Q28 122 54 147Q76 121 110 164H284Q301 134 340 143Q378 92 440 141V172Z"
        />
      </svg>
    </aside>
    <main id="content" tabindex="-1">
      <RouterView v-if="session.user && (session.user.role === 'student' || $route.path !== '/')" />
      <Reports v-else-if="session.user" />
      <form v-else class="card signin" @submit.prevent="signIn">
        <h1>{{ registering ? 'Create a student account' : 'CampusCare sign in' }}</h1>
        <p v-if="notice" role="status" class="alert alert-success">{{ notice }}</p>
        <p v-else>
          {{
            registering
              ? 'Student accounts require administrator approval.'
              : 'Report a campus issue or track repair work.'
          }}
        </p>
        <label v-if="registering"
          >Full name<input
            v-model.trim="form.name"
            class="form-control"
            autocomplete="name"
            maxlength="100"
            required
        /></label>
        <label
          >Email<input
            v-model.trim="form.email"
            class="form-control mb-3"
            type="email"
            autocomplete="username"
            required
        /></label>
        <label
          >Password<input
            v-model="form.password"
            class="form-control mb-3"
            type="password"
            :autocomplete="registering ? 'new-password' : 'current-password'"
            :minlength="registering ? 12 : 1"
            required
        /></label>
        <template v-if="registering">
          <small class="mb-2">Use at least 12 characters and no more than 72 bytes.</small>
          <label
            >Confirm password<input
              v-model="form.password_confirmation"
              type="password"
              autocomplete="new-password"
              class="form-control"
              required
          /></label>
        </template>
        <label v-else
          ><input v-model="form.remember" type="checkbox" class="form-check-input" /> Remember me on
          this device</label
        >
        <button class="btn btn-success" :disabled="busy">
          {{ registering ? 'Submit registration' : 'Sign in' }}
        </button>
        <button type="button" class="btn btn-link mt-2" :disabled="busy" @click="switchMode">
          {{ registering ? 'Back to sign in' : 'Create a student account' }}
        </button>
      </form>
    </main>
  </div>
</template>
