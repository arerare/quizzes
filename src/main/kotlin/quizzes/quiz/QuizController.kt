package quizzes.quiz

import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController

@RestController
@RequestMapping("/api/quizzes")
class QuizController(private val service: QuizService) {

    @GetMapping
    fun list(): List<QuizSummary> = service.list()

    @GetMapping("/{id}")
    fun details(@PathVariable id: String): QuizDetails = service.details(id)

    @PostMapping("/{id}/guess")
    fun guess(@PathVariable id: String, @RequestBody req: GuessRequest): GuessResponse = service.guess(id, req)

    @PostMapping("/{id}/reveal")
    fun reveal(@PathVariable id: String): List<RevealedAnswer> = service.reveal(id)
}
