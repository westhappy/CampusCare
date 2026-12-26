<script setup>
defineOptions({ name: "StudentReport" })
import {reactive,ref,watch} from 'vue'
import {useRoute,useRouter} from 'vue-router'
import {api,useSession} from './session'
const session=useSession()
const route=useRoute(),router=useRouter()
const fields={title:'Title',location_building:'Building',location_floor:'Floor',location_room:'Room or area'}
const form=reactive({priority:'medium',category_id:''})
const issue=ref(null),categories=ref([]),busy=ref(false),error=ref('')
watch(()=>route.params.id,async(id,old,cleanup)=>{
  const abort=new AbortController()
  cleanup(()=>abort.abort())
  issue.value=null; error.value=''
  try{
    const res=await api.get(id?'/api/v1/issues/'+encodeURIComponent(id):'/api/v1/categories',{signal:abort.signal})
    if(id)issue.value=res.data.data
    else categories.value=res.data
  }catch{if(!abort.signal.aborted)error.value='Cannot load this page. Check access or sign in again.'}
},{immediate:true})
async function submit(){
  if(busy.value)return
  busy.value=true;error.value=''
  try{
    const res=await api.post('/api/v1/issues',form)
    await router.push('/issues/'+res.data.data.id)
  }catch(e){error.value=e.response?.data?.message||'Cannot confirm submission. Check before retrying.'}
  finally{busy.value=false}
}
</script>
<template>
  <section class="card p-4">
    <p v-if="error" role="alert" class="alert alert-danger">{{error}}</p>
    <template v-if="route.params.id">
      <div v-if="issue">
        <p class="text-success text-uppercase">Report #{{issue.id}} · {{issue.status.replaceAll('_',' ')}}</p>
        <h1>{{issue.title}}</h1>
        <p>{{issue.location_building}} · Floor {{issue.location_floor}} · {{issue.location_room}}</p>
        <p>{{issue.description}}</p>
        <h2 class="fs-5 mt-4">Status history</h2>
        <ol class="list-unstyled">
          <li v-for="(event,index) in issue.history" :key="index" class="border-start border-success ps-3 py-2">
            <strong class="text-capitalize">{{event.new_status.replaceAll("_"," ")}}</strong>
            <time class="ms-2 text-secondary small" :datetime="event.created_at">{{new Date(event.created_at).toLocaleString("en-GB")}}</time>
          </li>
        </ol>
      </div>
      <RouterLink v-if="session.user.role==='student'" to="/">Report another issue</RouterLink>
    </template>
    <form v-else @submit.prevent="submit">
      <h1 class="mb-4">Report an issue</h1>
      <label v-for="(label,key) in fields" :key="key">{{label}}<input v-model.trim="form[key]" class="form-control" required :maxlength="key==='title'?100:255"></label>
      <label>Category<select v-model="form.category_id" class="form-select" required>
        <option value="" disabled>Choose a category</option>
        <option v-for="item in categories" :key="item.id" :value="item.id">{{item.name}}</option>
      </select></label>
      <label>Priority<select v-model="form.priority" class="form-select"><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option></select></label>
      <label>Description<textarea v-model.trim="form.description" class="form-control" rows="3" maxlength="5000" required></textarea></label>
      <button class="btn btn-success" :disabled="busy||!categories.length">Submit report</button>
    </form>
  </section>
</template>
