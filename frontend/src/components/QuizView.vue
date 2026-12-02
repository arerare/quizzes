<script setup>
import { ref } from 'vue'
import { useQuizSession } from '../composables/useQuizSession.js'
import QuizMap from './QuizMap.vue'
import AnswerGrid from './AnswerGrid.vue'
import HighscoreList from './HighscoreList.vue'

const props = defineProps({ quiz: Object, category: String })
const emit = defineEmits(['back'])

const zoom = ref(1)
const {
  slots, limitText, answer, running, finished, name, scores, mapData,
  correctCount, regionStatus, chips, timeLabel, message,
  load, start, giveUp, onInput, normalizeLimit, leave,
} = useQuizSession(props.quiz)
load()

function back() {
  if (leave()) emit('back')
}
</script>

<template>
  <h1>{{ quiz.title }}</h1>
  <div class="bar">
    <button class="giveup" @click="back">← {{ category }}</button>
    <input v-model="name" class="name-input" type="text" maxlength="20" placeholder="Your name" :disabled="running">
  </div>
  <div class="bar">
    <label>Time limit (mm:ss): <input v-model="limitText" class="limit" type="text" placeholder="10:00" :disabled="running" @blur="normalizeLimit"></label>
    <button @click="start">{{ finished ? 'Restart' : 'Start' }}</button>
    <button v-if="running" class="giveup" @click="giveUp">Give up</button>
    <span class="timer">{{ timeLabel }}</span>
  </div>
  <div class="bar">
    <input v-model="answer" class="answer" type="text" placeholder="Type an answer…"
           autocomplete="off" :disabled="!running" @input="onInput">
    <span>{{ correctCount }} / {{ slots.length }}</span>
  </div>
  <div class="msg" :class="{ hurray: finished && correctCount === slots.length }">{{ message }}</div>
  <div v-if="mapData" class="zoom">
    <button class="giveup" :disabled="zoom <= 1" @click="zoom--">−</button>
    <button class="giveup" :disabled="zoom >= 4" @click="zoom++">+</button>
    <small>Zoom {{ zoom }}×</small>
  </div>
  <QuizMap v-if="mapData" :map-data="mapData" :region-status="regionStatus" :zoom="zoom" :chips="chips" />
  <AnswerGrid v-else :slots="slots" />
  <HighscoreList :scores="scores" />
</template>
