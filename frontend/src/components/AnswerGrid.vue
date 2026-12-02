<script setup>
defineProps({ slots: Array })
</script>

<template>
  <div class="grid">
    <div v-for="s in slots" :key="s.index" class="card" :class="s.status">
      <div class="num">{{ s.label }}</div>
      <div class="name">{{ s.answer }}</div>
    </div>
  </div>
</template>
