<script setup>
import { ref, watch } from 'vue'
import * as api from '../api.js'
import { useQuizSession } from '../composables/useQuizSession.js'
import QuizMap from './QuizMap.vue'
import AnswerGrid from './AnswerGrid.vue'
import HighscoreList from './HighscoreList.vue'

const props = defineProps({ quiz: Object, mapName: String })

const zoom = ref(1)
const {
  slots, limitText, answer, running, finished, name, scores, mapData,
  correctCount, groupCounts, regionStatus, chips, timeLabel, message,
  load, start, giveUp, onInput, normalizeLimit, leave,
} = useQuizSession(props.quiz)
load()

// optional map override (e.g. a continent while playing the world quiz); region ids are shared
const overrideMap = ref(null)
watch(() => props.mapName, async name => {
  overrideMap.value = name && name !== props.quiz.map ? await api.getMap(name) : null
}, { immediate: true })

defineExpose({ leave })
</script>

<template>
  <div class="bar">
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
  <div v-if="groupCounts.length" class="groups">
    <span v-for="g in groupCounts" :key="g.name" :class="['group', { done: g.found === g.total }]">{{ g.name }} {{ g.found }}/{{ g.total }}</span>
  </div>
  <div class="msg" :class="{ hurray: finished && correctCount === slots.length }">{{ message }}</div>
  <div v-if="mapData" class="zoom">
    <button class="giveup" :disabled="zoom <= 1" @click="zoom--">−</button>
    <button class="giveup" :disabled="zoom >= 4" @click="zoom++">+</button>
    <small>Zoom {{ zoom }}×</small>
  </div>
  <QuizMap v-if="mapData" :map-data="overrideMap || mapData" :region-status="regionStatus" :zoom="zoom" :chips="chips" />
  <AnswerGrid v-else :slots="slots" />
  <HighscoreList :scores="scores" />
</template>
