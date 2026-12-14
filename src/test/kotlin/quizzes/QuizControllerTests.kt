package quizzes

import org.junit.jupiter.api.Test
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import quizzes.highscore.HighscoreController
import quizzes.highscore.ScoreRequest
import quizzes.quiz.GuessRequest
import quizzes.quiz.QuizController
import quizzes.quiz.QuizRepository
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

@SpringBootTest
class QuizControllerTests @Autowired constructor(
    private val repository: QuizRepository,
    private val controller: QuizController,
    private val highscores: HighscoreController,
    private val mapper: tools.jackson.databind.json.JsonMapper,
) {
    private val id = "man-utd-2026-27"

    @Test
    fun `quizzes are loaded from resources`() {
        assertTrue(repository.all().any { it.id == id })
    }

    @Test
    fun `map quiz exposes regions and accepts aliases`() {
        val quiz = controller.details("european-countries")
        assertEquals("europe", quiz.map)
        assertTrue(quiz.slots.all { it.region != null })
        assertNull(controller.guess("european-countries", GuessRequest("Atlantis")).index)
        assertTrue(controller.guess("european-countries", GuessRequest("czech republic")).index != null)
    }

    @Test
    fun `every map quiz matches the regions in its map file`() {
        val mapQuizzes = repository.all().filter { it.map != null }
        assertEquals(16, mapQuizzes.size)
        for (q in mapQuizzes) {
            val file = java.io.File("frontend/public/maps/${q.map}.json")
            val regions: Set<String> = mapper.readTree(file).get("regions").values().map { node -> node.get("id").asString() }.toSet()
            val expected: Set<String> = q.items.map { item -> item.region!! }.toSet()
            assertEquals(expected, regions, q.id)
        }
    }

    @Test
    fun `guess ignores case and accents`() {
        val index = repository.find(id)!!.items.indexOfFirst { it.answer == "Martínez" }
        assertEquals(index, controller.guess(id, GuessRequest("MARTINEZ")).index)
    }

    @Test
    fun `misspelled or already found guess is not accepted`() {
        assertNull(controller.guess(id, GuessRequest("Fernandez")).index)
        val index = controller.guess(id, GuessRequest("Mount")).index!!
        assertNull(controller.guess(id, GuessRequest("Mount", listOf(index))).index)
    }

    @Test
    fun `highscores are per quiz ordered by correct then fastest time`() {
        highscores.add(id, ScoreRequest("A", 10, 100))
        highscores.add(id, ScoreRequest("B", 12, 300))
        val top = highscores.add(id, ScoreRequest("C", 12, 200))
        assertEquals(listOf("C", "B", "A"), top.map { it.name })
        assertEquals(3, highscores.add(id, ScoreRequest("D", 0, 5)).size)
    }
}
