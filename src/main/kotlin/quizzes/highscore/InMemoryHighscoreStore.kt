package quizzes.highscore

import org.springframework.stereotype.Component

/** In-memory only: highscores are lost when the app stops. */
@Component
class InMemoryHighscoreStore : HighscoreStore {
    private val scores = mutableMapOf<String, MutableList<Highscore>>()

    @Synchronized
    override fun top(quizId: String): List<Highscore> = scores[quizId].orEmpty().toList()

    @Synchronized
    override fun add(quizId: String, score: Highscore): List<Highscore> {
        val list = scores.getOrPut(quizId) { mutableListOf() }
        list += score
        list.sortWith(compareByDescending<Highscore> { it.correct }.thenBy { it.seconds })
        while (list.size > MAX_ENTRIES) list.removeLast()
        return list.toList()
    }

    private companion object {
        const val MAX_ENTRIES = 10
    }
}
