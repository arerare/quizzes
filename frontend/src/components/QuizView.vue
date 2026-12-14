<script setup>
import { ref, computed } from 'vue'
import TypeMode from './TypeMode.vue'
import ClickMode from './ClickMode.vue'

const props = defineProps({ quiz: Object, quizzes: { type: Array, default: () => [] }, category: String })
const emit = defineEmits(['back'])

const mode = ref('type')
const current = ref(null)

const MAPS = [
  ['world-countries', '🌍 World'],
  ['european-countries', 'Europe'],
  ['asian-countries', 'Asia'],
  ['african-countries', 'Africa'],
  ['north-american-countries', 'North America'],
  ['south-american-countries', 'South America'],
  ['oceanian-countries', 'Oceania'],
]
const isWorld = props.quiz.id === 'world-countries'
const VIEWS = [
  ['world', '🌍 World'], ['europe', 'Europe'], ['asia', 'Asia'], ['africa', 'Africa'],
  ['north-america', 'North America'], ['south-america', 'South America'], ['oceania', 'Oceania'],
]
const view = ref('world')
const base = ref(props.quiz)
const kind = ref('names')
const capitalsOf = q => props.quizzes.find(v => v.variantOf === q.id)
const hasCapitals = computed(() => !!capitalsOf(props.quiz))
const active = computed(() => (kind.value === 'capitals' && capitalsOf(base.value)) || base.value)
const maps = computed(() => {
  if (isWorld || !MAPS.some(([id]) => id === props.quiz.id)) return []
  return MAPS.map(([id, label]) => ({ label, quiz: props.quizzes.find(q => q.id === id) })).filter(m => m.quiz)
})

function setMap(q) {
  if (q.id !== base.value.id && current.value.leave()) base.value = q
}

function setKind(k) {
  if (k !== kind.value && current.value.leave()) kind.value = k
}

function setMode(m) {
  if (m !== mode.value && current.value.leave()) mode.value = m
}

function back() {
  if (current.value.leave()) emit('back')
}
</script>

<template>
  <h1>{{ active.title }}</h1>
  <div class="bar">
    <button class="giveup" @click="back">← {{ category }}</button>
  </div>
  <div v-if="isWorld && quiz.map" class="mode">
    <button v-for="[id, label] in VIEWS" :key="id" :class="{ active: view === id }" @click="view = id">{{ label }}</button>
  </div>
  <div v-if="maps.length" class="mode">
    <button v-for="m in maps" :key="m.quiz.id" :class="{ active: base.id === m.quiz.id }" @click="setMap(m.quiz)">{{ m.label }}</button>
  </div>
  <div v-if="hasCapitals" class="mode">
    <button :class="{ active: kind === 'names' }" @click="setKind('names')">🏳️ Names</button>
    <button :class="{ active: kind === 'capitals' }" @click="setKind('capitals')">🏛️ Capitals</button>
  </div>
  <div v-if="active.map" class="mode">
    <button :class="{ active: mode === 'type' }" @click="setMode('type')">⌨️ Type</button>
    <button :class="{ active: mode === 'click' }" @click="setMode('click')">🖱️ Point &amp; click</button>
  </div>
  <ClickMode v-if="mode === 'click'" :key="'click-' + active.id" ref="current" :quiz="active" :map-name="isWorld ? view : null" />
  <TypeMode v-else :key="'type-' + active.id" ref="current" :quiz="active" :map-name="isWorld ? view : null" />
</template>
