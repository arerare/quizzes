package quizzes.highscore

import org.springframework.stereotype.Service
import quizzes.quiz.QuizService

@Service
class HighscoreService(private val quizzes: QuizService, private val store: HighscoreStore) {

    fun top(quizId: String): List<Highscore> = store.top(quizId)

    /** Invalid scores are ignored; the current list is returned either way. */
    fun add(quizId: String, req: ScoreRequest): List<Highscore> {
        val total = quizzes.get(quizId).items.size
        if (req.correct !in 1..total || req.seconds < 0) return store.top(quizId)
        val name = req.name.trim().take(20).ifEmpty { "Anonymous" }
        return store.add(quizId, Highscore(name, req.correct, total, req.seconds))
    }
}
