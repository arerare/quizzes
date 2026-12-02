<script setup>
defineProps({ categories: Array })
defineEmits(['select'])
</script>

<template>
  <div class="picker">
    <button v-for="c in categories" :key="c.name" class="quiz-card" @click="$emit('select', c.name)">
      <strong>{{ c.name }}</strong>
      <small>{{ c.count }} {{ c.count === 1 ? 'quiz' : 'quizzes' }}</small>
    </button>
  </div>
</template>
