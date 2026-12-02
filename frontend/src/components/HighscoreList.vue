<script setup>
import { fmt } from '../time.js'

defineProps({ scores: Array })
</script>

<template>
  <h2>Highscores</h2>
  <ol v-if="scores.length" class="scores">
    <li v-for="(h, i) in scores" :key="i">
      {{ h.name }} – {{ h.correct }}/{{ h.total }} in {{ fmt(h.seconds) }}
    </li>
  </ol>
  <p v-else>No scores yet.</p>
</template>
