<script setup>
defineProps({ roles: { type: Array, required: true } })
</script>
<template>
  <section class="card p-4">
    <h1>Access required</h1>
    <p role="alert">
      {{ roles.includes('staff') ? 'Staff' : 'Administrator' }} access required. Your account cannot
      open this page.
    </p>
    <RouterLink class="btn btn-success d-inline-flex align-items-center align-self-start" to="/"
      >Go to the start page</RouterLink
    >
  </section>
</template>
