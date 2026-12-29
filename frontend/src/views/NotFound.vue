<script setup>
defineOptions({ name: 'PageNotFound' })
</script>
<template>
  <section class="card p-4">
    <h1>Page not found</h1>
    <p>This address does not match a CampusCare page. Check the link or go back to the start.</p>
    <RouterLink class="btn btn-success d-inline-flex align-items-center align-self-start" to="/"
      >Go to the start page</RouterLink
    >
  </section>
</template>
