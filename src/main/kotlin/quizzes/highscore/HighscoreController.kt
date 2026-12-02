package quizzes.highscore

import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController

@RestController
@RequestMapping("/api/quizzes/{id}/highscores")
class HighscoreController(private val service: HighscoreService) {

    @GetMapping
    fun top(@PathVariable id: String): List<Highscore> = service.top(id)

    @PostMapping
    fun add(@PathVariable id: String, @RequestBody req: ScoreRequest): List<Highscore> = service.add(id, req)
}
