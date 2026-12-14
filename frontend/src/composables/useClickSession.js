import { ref, computed, onBeforeUnmount } from 'vue'
import * as api from '../api.js'
import { fmt, parseLimit } from '../time.js'

const MAX_TRIES = 2

/** Point-and-click game: the player is asked for a place and clicks it on the map. */
export function useClickSession(quiz) {
  const slots = ref([])            // [{ index, label, region, answer, status }]
  const queue = ref([])            // slot indexes still to ask, in random order
  const wrong = ref(0)             // wrong clicks on the current target
  const wrongRegion = ref(null)    // briefly highlighted wrong click
  const limitText = ref(fmt(quiz.defaultSeconds))
  const running = ref(false)
  const finished = ref(false)
  const secondsLeft = ref(0)
  const elapsed = ref(0)

  let timer = null
  let endAt = 0
  let startedAt = 0
  let flashTimer = null

  const target = computed(() => (running.value ? slots.value.find(s => s.index === queue.value[0]) : null))
  const correctCount = computed(() => slots.value.filter(s => s.status === 'correct' || s.status === 'late').length)
  const regionStatus = computed(() => Object.fromEntries(slots.value.map(s => [s.region, s.status])))
  const chips = computed(() => slots.value.filter(s => s.status !== 'pending'))
  const timeLabel = computed(() => (!running.value && !finished.value ? '--:--' : fmt(elapsed.value)))
  const message = computed(() => {
    if (!finished.value) return ''
    const total = slots.value.length
    if (correctCount.value === total) return '🎉 Hurray! You got every answer! 🎉'
    return `${secondsLeft.value > 0 ? 'Finished.' : "Time's up!"} You got ${correctCount.value} of ${total}. Missed places are shown in red.`
  })

  const limitSeconds = () => parseLimit(limitText.value, quiz.defaultSeconds)
  const normalizeLimit = () => { limitText.value = fmt(limitSeconds()) }

  async function load() {
    const [details, answers] = await Promise.all([api.getQuiz(quiz.id), api.reveal(quiz.id)])
    const names = Object.fromEntries(answers.map(a => [a.index, a.answer]))
    slots.value = details.slots.map(s => ({ ...s, answer: names[s.index], status: 'pending' }))
  }

  function shuffled(items) {
    const a = [...items]
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]]
    }
    return a
  }

  async function start() {
    if (!slots.value.length) await load()
    slots.value.forEach(s => { s.status = 'pending' })
    queue.value = shuffled(slots.value.map(s => s.index))
    wrong.value = 0
    finished.value = false
    running.value = true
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

  function finish() {
    if (!running.value) return
    running.value = false
    finished.value = true
    clearInterval(timer)
    for (const s of slots.value) if (s.status === 'pending') s.status = 'missed'
  }

  function giveUp() {
    if (running.value && confirm('Are you sure? Remaining places will be marked as missed.')) finish()
  }

  function advance(status) {
    target.value.status = status
    queue.value = queue.value.slice(1)
    wrong.value = 0
    if (!queue.value.length) finish()
  }

  function pick(regionId) {
    const t = target.value
    if (!t || regionStatus.value[regionId] !== 'pending') return
    if (regionId === t.region) return advance(wrong.value ? 'late' : 'correct') // 'late' = found on the second try
    wrongRegion.value = regionId
    clearTimeout(flashTimer)
    flashTimer = setTimeout(() => { wrongRegion.value = null }, 500)
    if (++wrong.value >= MAX_TRIES) advance('missed') // the correct place is revealed in red
  }

  function skip() {
    if (target.value) advance('missed')
  }

  function leave() {
    if (running.value && !confirm('Leave the quiz? Your progress will be lost.')) return false
    clearInterval(timer)
    running.value = false
    return true
  }

  onBeforeUnmount(() => { clearInterval(timer); clearTimeout(flashTimer) })

  return {
    slots, limitText, running, finished, target, wrong, wrongRegion,
    correctCount, regionStatus, chips, timeLabel, message,
    load, start, giveUp, skip, pick, normalizeLimit, leave,
  }
}
