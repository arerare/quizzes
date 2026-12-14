import { ref, computed, onBeforeUnmount } from 'vue'
import * as api from '../api.js'
import { fmt, parseLimit } from '../time.js'

/** State and game logic for playing one quiz. `quiz` is a quiz summary from the list endpoint. */
export function useQuizSession(quiz) {
  const slots = ref([])            // [{ index, label, region, answer, status: 'pending'|'correct'|'missed' }]
  const limitText = ref(fmt(quiz.defaultSeconds))
  const answer = ref('')
  const running = ref(false)
  const finished = ref(false)
  const secondsLeft = ref(0)
  const elapsed = ref(0)
  const name = ref(localStorage.getItem('quizName') || '')
  const scores = ref([])
  const mapData = ref(null)        // { width, height, regions: [{id, d, marker?}], context }

  let timer = null
  let endAt = 0
  let startedAt = 0
  let checking = false

  const correctCount = computed(() => slots.value.filter(s => s.status === 'correct').length)
  /** Per-group (e.g. continent) found/total counters; a slot in several groups counts in each. Empty if the quiz has no groups. */
  const groupCounts = computed(() => {
    const counts = {}
    for (const s of slots.value) {
      for (const g of s.groups || []) {
        counts[g] ??= { name: g, found: 0, total: 0 }
        counts[g].total++
        if (s.status === 'correct') counts[g].found++
      }
    }
    return Object.values(counts)
  })
  const regionStatus = computed(() => Object.fromEntries(slots.value.map(s => [s.region, s.status])))
  const chips = computed(() => slots.value.filter(s => s.status !== 'pending'))
  const timeLabel = computed(() => (!running.value && !finished.value ? '--:--' : fmt(elapsed.value)))
  const message = computed(() => {
    if (!finished.value) return ''
    const total = slots.value.length
    if (correctCount.value === total) return '🎉 Hurray! You got every answer! 🎉'
    return `${secondsLeft.value > 0 ? 'You gave up.' : "Time's up!"} You got ${correctCount.value} of ${total}. Missed answers are shown in red.`
  })

  const limitSeconds = () => parseLimit(limitText.value, quiz.defaultSeconds)
  const normalizeLimit = () => { limitText.value = fmt(limitSeconds()) }

  async function loadSlots() {
    const q = await api.getQuiz(quiz.id)
    slots.value = q.slots.map(s => ({ ...s, answer: '', status: 'pending' }))
  }

  async function load() {
    const [, , map] = await Promise.all([
      loadSlots(),
      api.getHighscores(quiz.id).then(s => { scores.value = s }),
      quiz.map ? api.getMap(quiz.map) : null,
    ])
    mapData.value = map
  }

  async function start() {
    await loadSlots()
    finished.value = false
    running.value = true
    answer.value = ''
    startedAt = Date.now()
    endAt = startedAt + limitSeconds() * 1000
    clearInterval(timer)
    timer = setInterval(tick, 250)
    elapsed.value = 0
    tick()
  }

  function tick() {
    elapsed.value = Math.min(Math.floor((Date.now() - startedAt) / 1000), Math.round((endAt - startedAt) / 1000))
    secondsLeft.value = Math.max(0, Math.ceil((endAt - Date.now()) / 1000))
    if (secondsLeft.value <= 0) finish()
  }

  function giveUp() {
    if (running.value && confirm('Are you sure? All answers will be shown.')) finish()
  }

  async function finish() {
    if (!running.value) return
    running.value = false
    finished.value = true
    clearInterval(timer)
    const used = Math.round((Date.now() - startedAt) / 1000)
    elapsed.value = Math.min(used, Math.round((endAt - startedAt) / 1000))
    secondsLeft.value = 0
    for (const r of await api.reveal(quiz.id)) {
      const slot = slots.value.find(s => s.index === r.index)
      if (slot && slot.status === 'pending') {
        slot.status = 'missed'
        slot.answer = r.answer
      }
    }
    await saveScore(used)
  }

  async function saveScore(seconds) {
    if (correctCount.value === 0) return
    localStorage.setItem('quizName', name.value)
    scores.value = await api.saveHighscore(quiz.id, { name: name.value, correct: correctCount.value, seconds })
  }

  async function onInput() {
    if (!running.value || !answer.value.trim() || checking) return
    checking = true
    const typed = answer.value
    try {
      const found = slots.value.filter(s => s.status === 'correct').map(s => s.index)
      const hit = await api.guess(quiz.id, typed, found)
      if (hit.index != null && running.value) {
        const slot = slots.value.find(s => s.index === hit.index)
        slot.status = 'correct'
        slot.answer = hit.answer
        if (answer.value === typed) answer.value = ''
        if (correctCount.value === slots.value.length) finish()
      }
    } finally {
      checking = false
    }
    // user may have typed more while the request was in flight
    if (answer.value !== typed) onInput()
  }

  /** Stops the timer; returns false if the user declines to abandon a running quiz. */
  function leave() {
    if (running.value && !confirm('Leave the quiz? Your progress will be lost.')) return false
    clearInterval(timer)
    running.value = false
    return true
  }

  onBeforeUnmount(() => clearInterval(timer))

  return {
    slots, limitText, answer, running, finished, name, scores, mapData,
    correctCount, groupCounts, regionStatus, chips, timeLabel, message,
    load, start, giveUp, onInput, normalizeLimit, leave,
  }
}
