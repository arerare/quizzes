package quizzes.quiz

import org.springframework.http.HttpStatus
import org.springframework.web.server.ResponseStatusException

data class QuizItem(
    val label: String,
    val answer: String,
    val aliases: List<String> = emptyList(),
    val region: String? = null,
    val groups: List<String> = emptyList(),
)

data class QuizDefinition(
    val id: String,
    val title: String,
    val description: String = "",
    val category: String = "Other",
    val defaultSeconds: Int = 600,
    val map: String? = null,
    val variantOf: String? = null,
    val items: List<QuizItem>,
)

class QuizNotFoundException : ResponseStatusException(HttpStatus.NOT_FOUND, "Unknown quiz")
