package quizzes.quiz

import org.springframework.core.io.support.PathMatchingResourcePatternResolver
import org.springframework.stereotype.Component
import tools.jackson.databind.json.JsonMapper
import tools.jackson.module.kotlin.readValue

/**
 * Loads every JSON file in the classpath folder `quizzes` at startup. To add a quiz, drop a new
 * file in `src/main/resources/quizzes/` (see README) – no code changes needed.
 */
@Component
class QuizRepository(mapper: JsonMapper) {
    private val quizzes: List<QuizDefinition> =
        PathMatchingResourcePatternResolver().getResources("classpath*:quizzes/*.json")
            .map { res -> res.inputStream.use { mapper.readValue<QuizDefinition>(it) }.also { QuizValidator.validate(it, res.filename) } }
            .sortedWith(compareBy({ it.category }, { it.title }))
            .also(QuizValidator::validateUniqueIds)

    fun all(): List<QuizDefinition> = quizzes
    fun find(id: String): QuizDefinition? = quizzes.firstOrNull { it.id == id }
}
