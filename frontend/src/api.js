const json = async res => {
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json()
}

const post = (url, body) =>
  fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  }).then(json)

const quizUrl = id => `/api/quizzes/${id}`

export const listQuizzes = () => fetch('/api/quizzes').then(json)
export const getQuiz = id => fetch(quizUrl(id)).then(json)
export const guess = (id, answer, found) => post(`${quizUrl(id)}/guess`, { answer, found })
export const reveal = id => post(`${quizUrl(id)}/reveal`)
export const getHighscores = id => fetch(`${quizUrl(id)}/highscores`).then(json)
export const saveHighscore = (id, score) => post(`${quizUrl(id)}/highscores`, score)
export const getMap = name => fetch(`/maps/${name}.json`).then(json)
