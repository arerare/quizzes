package quizzes.highscore

import org.springframework.jdbc.core.simple.JdbcClient
import org.springframework.stereotype.Component
import org.springframework.transaction.annotation.Transactional

/** Persists highscores in the database, keeping the top [MAX_ENTRIES] per quiz. */
@Component
class JdbcHighscoreStore(private val jdbc: JdbcClient) : HighscoreStore {

    override fun top(quizId: String): List<Highscore> =
        jdbc.sql(
            "SELECT name, correct, total, seconds FROM highscore WHERE quiz_id = :q " +
                "ORDER BY correct DESC, seconds, id LIMIT $MAX_ENTRIES"
        ).param("q", quizId)
            .query { rs, _ -> Highscore(rs.getString("name"), rs.getInt("correct"), rs.getInt("total"), rs.getInt("seconds")) }
            .list()

    @Transactional
    override fun add(quizId: String, score: Highscore): List<Highscore> {
        jdbc.sql("INSERT INTO highscore (quiz_id, name, correct, total, seconds) VALUES (:q, :n, :c, :t, :s)")
            .param("q", quizId).param("n", score.name).param("c", score.correct)
            .param("t", score.total).param("s", score.seconds)
            .update()
        jdbc.sql(
            "DELETE FROM highscore WHERE quiz_id = :q AND id NOT IN (" +
                "SELECT id FROM (SELECT id FROM highscore WHERE quiz_id = :q " +
                "ORDER BY correct DESC, seconds, id LIMIT $MAX_ENTRIES) t)"
        ).param("q", quizId).update()
        return top(quizId)
    }

    private companion object {
        const val MAX_ENTRIES = 10
    }
}
