<script setup>
import { revision } from './live'
import { reactive, ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, useSession } from './session'
defineOptions({ name: 'IssueList' })
const session = useSession(),
  route = useRoute(),
  router = useRouter()
const labels = { student: 'My reports', staff: 'Assigned work orders', admin: 'All work orders' }
const statuses = ['submitted', 'acknowledged', 'assigned', 'in_progress', 'resolved', 'closed']
const defaults = {
  q: '',
  status: '',
  priority: '',
  category_id: '',
  location: '',
  date: '',
  sort: 'newest',
}
const form = reactive({ ...defaults })
const results = ref(null),
  categories = ref([]),
  error = ref(''),
  categoryError = ref(false),
  retry = ref(0)
onMounted(async () => {
  try {
    categories.value = (await api.get('/api/v1/categories')).data
  } catch {
    categoryError.value = true
  }
})
watch(
  [() => route.fullPath, retry, revision],
  async (_, prev, cleanup) => {
    const controller = new AbortController()
    cleanup(() => controller.abort())
    const background = prev?.length && prev[0] === route.fullPath && prev[1] === retry.value
    if (!background) results.value = null
    error.value = ''
    const params = {}
    for (const key of Object.keys(defaults)) {
      const applied = typeof route.query[key] === 'string' ? route.query[key] : defaults[key]
      if (!background) form[key] = applied
      if (applied) params[key] = applied
    }
    params.page = route.query.page || 1
    try {
      const response = await api.get('/api/v1/issues', { params, signal: controller.signal })
      if (!controller.signal.aborted) results.value = response.data
    } catch (e) {
      if (!controller.signal.aborted)
        error.value =
          e.response?.status === 422
            ? 'Check your filters or reset them.'
            : 'Could not load reports. Try again or sign in again.'
    }
  },
  { immediate: true },
)
function search() {
  const query = Object.fromEntries(Object.entries(form).filter(([, v]) => v))
  router.push({ path: '/issues', query })
}
function reset() {
  Object.assign(form, defaults)
  router.push('/issues')
}
function go(page) {
  router.push({ path: '/issues', query: { ...route.query, page } })
}
</script>
<template>
  <h1>{{ labels[session.user.role] }}</h1>
  <form class="card p-3 my-3" @submit.prevent="search">
    <div class="row gx-3">
      <label class="col-sm-7"
        >Search reports<input
          v-model.trim="form.q"
          type="search"
          maxlength="100"
          placeholder="Title or description"
          class="form-control"
      /></label>
      <label class="col-sm-5"
        >Location<input
          v-model.trim="form.location"
          maxlength="100"
          placeholder="Building, floor or room"
          class="form-control"
      /></label>
      <label class="col-sm-4"
        >Status<select v-model="form.status" class="form-select">
          <option value="">All statuses</option>
          <option v-for="s in statuses" :key="s" :value="s">
            {{ s[0].toUpperCase() + s.slice(1).replaceAll('_', ' ') }}
          </option>
        </select></label
      >
      <label class="col-sm-4"
        >Priority<select v-model="form.priority" class="form-select">
          <option value="">All priorities</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select></label
      >
      <label class="col-sm-4"
        >Category<select v-model="form.category_id" class="form-select">
          <option value="">All categories</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option></select
        ><span v-if="categoryError" role="alert">Categories unavailable.</span></label
      >
      <label class="col-sm-6"
        >Submitted on (UTC)<input v-model="form.date" type="date" class="form-control"
      /></label>
      <label class="col-sm-6"
        >Sort by<select v-model="form.sort" class="form-select">
          <option value="newest">Newest first</option>
          <option value="oldest">Oldest first</option>
          <option value="priority">Highest priority</option>
        </select></label
      >
    </div>
    <div>
      <button class="btn btn-success">Apply filters</button
      ><button type="button" class="btn btn-link" @click="reset">Reset</button>
    </div>
  </form>
  <div v-if="error" role="alert">
    {{ error }} <button class="btn btn-outline-success" @click="retry++">Retry</button>
  </div>
  <p v-else-if="!results" role="status">Loading reports…</p>
  <section v-else aria-label="Search results">
    <p v-if="!results.data.length" role="status">No reports found.</p>
    <p v-else role="status">
      {{ results.meta.from }}–{{ results.meta.to }} of {{ results.meta.total }}
    </p>
    <article v-for="item in results.data" :key="item.id" class="card p-3 mb-3 text-break">
      <div class="d-flex justify-content-between text-capitalize small mb-2">
        <strong class="text-success"
          >#{{ item.id }} · {{ item.status.replaceAll('_', ' ') }}</strong
        >
        <span>{{ item.priority }} priority</span>
      </div>
      <h2 class="fs-5">
        <RouterLink class="link-dark" :to="'/issues/' + item.id">{{ item.title }}</RouterLink>
      </h2>
      <div>
        {{ item.location_building }} · Floor {{ item.location_floor }} · {{ item.location_room }}
      </div>
      <time v-if="item.created_at" :datetime="item.created_at" class="small text-secondary">{{
        new Date(item.created_at).toLocaleString('en-GB')
      }}</time>
    </article>
    <nav
      v-if="results.meta.last_page > 1 || results.meta.current_page > 1"
      aria-label="Report pages"
      class="d-flex justify-content-between"
    >
      <button
        class="btn btn-outline-success"
        :disabled="results.meta.current_page <= 1"
        @click="go(Math.min(results.meta.current_page - 1, results.meta.last_page))"
      >
        Previous
      </button>
      <button
        class="btn btn-outline-success"
        :disabled="results.meta.current_page >= results.meta.last_page"
        @click="go(results.meta.current_page + 1)"
      >
        Next
      </button>
    </nav>
  </section>
</template>
