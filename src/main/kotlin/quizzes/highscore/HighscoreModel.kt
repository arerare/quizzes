package quizzes.highscore

data class ScoreRequest(val name: String, val correct: Int, val seconds: Int)
data class Highscore(val name: String, val correct: Int, val total: Int, val seconds: Int)

/** Storage abstraction so highscores can later be persisted (file, database) without touching the service. */
interface HighscoreStore {
    fun top(quizId: String): List<Highscore>

    /** Adds the score and returns the updated top list. */
    fun add(quizId: String, score: Highscore): List<Highscore>
}
