<script setup>
import { ref, watch } from 'vue'
import * as api from '../api.js'
import { useClickSession } from '../composables/useClickSession.js'
import QuizMap from './QuizMap.vue'

const props = defineProps({ quiz: Object, mapName: String })

const zoom = ref(1)
const mapData = ref(null)
const {
  slots, limitText, running, finished, target, wrong, wrongRegion,
  correctCount, regionStatus, chips, timeLabel, message,
  load, start, giveUp, skip, pick, normalizeLimit, leave,
} = useClickSession(props.quiz)
load()
watch(() => props.mapName || props.quiz.map, name => api.getMap(name).then(m => { mapData.value = m }), { immediate: true })

defineExpose({ leave })
</script>

<template>
  <div class="bar">
    <label>Time limit (mm:ss): <input v-model="limitText" class="limit" type="text" placeholder="10:00" :disabled="running" @blur="normalizeLimit"></label>
    <button :disabled="!slots.length || !mapData" @click="start">{{ finished ? 'Restart' : 'Start' }}</button>
    <button v-if="running" class="giveup" @click="giveUp">Give up</button>
    <span class="timer">{{ timeLabel }}</span>
  </div>
  <div class="bar">
    <span v-if="target" class="prompt">Click: {{ target.answer }}</span>
    <small v-if="target">Try {{ wrong + 1 }} of 2</small>
    <button v-if="target" class="giveup" @click="skip">Skip</button>
    <span class="count">{{ correctCount }} / {{ slots.length }}</span>
  </div>
  <div class="msg" :class="{ hurray: finished && correctCount === slots.length }">{{ message }}</div>
  <div v-if="mapData" class="zoom">
    <button class="giveup" :disabled="zoom <= 1" @click="zoom--">−</button>
    <button class="giveup" :disabled="zoom >= 4" @click="zoom++">+</button>
    <small>Zoom {{ zoom }}×</small>
  </div>
  <QuizMap v-if="mapData" :map-data="mapData" :region-status="regionStatus" :zoom="zoom" :chips="chips"
           :clickable="running" :wrong-region="wrongRegion" @pick="pick" />
</template>
