<script setup>
import { ref, computed, onMounted } from 'vue'
import { listQuizzes } from './api.js'
import CategoryPicker from './components/CategoryPicker.vue'
import QuizList from './components/QuizList.vue'
import QuizView from './components/QuizView.vue'

const quizzes = ref([])
const category = ref(null)   // selected category name
const quiz = ref(null)       // selected quiz summary

const listed = computed(() => quizzes.value.filter(q => !q.variantOf))
const categories = computed(() => {
  const counts = {}
  for (const q of listed.value) counts[q.category] = (counts[q.category] || 0) + 1
  return Object.entries(counts).map(([name, count]) => ({ name, count }))
})
const categoryQuizzes = computed(() => listed.value.filter(q => q.category === category.value))

onMounted(async () => { quizzes.value = await listQuizzes() })
</script>

<template>
  <main>
    <QuizView v-if="quiz" :key="quiz.id" :quiz="quiz" :quizzes="quizzes" :category="category" @back="quiz = null" />
    <template v-else>
      <h1>Quizzes</h1>
      <CategoryPicker v-if="!category" :categories="categories" @select="category = $event" />
      <QuizList v-else :category="category" :quizzes="categoryQuizzes" @select="quiz = $event" @back="category = null" />
    </template>
  </main>
</template>
