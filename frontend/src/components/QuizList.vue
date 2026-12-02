<script setup>
import { fmt } from '../time.js'

defineProps({ category: String, quizzes: Array })
defineEmits(['select', 'back'])
</script>

<template>
  <div class="bar">
    <button class="giveup" @click="$emit('back')">← All categories</button>
    <h2 class="crumb">{{ category }}</h2>
  </div>
  <div class="picker">
    <button v-for="q in quizzes" :key="q.id" class="quiz-card" @click="$emit('select', q)">
      <strong>{{ q.title }}</strong>
      <span>{{ q.description }}</span>
      <small>{{ q.count }} answers · {{ fmt(q.defaultSeconds) }}</small>
    </button>
  </div>
</template>
