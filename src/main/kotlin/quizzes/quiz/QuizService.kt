package quizzes.quiz

import org.springframework.stereotype.Service

@Service
class QuizService(private val repository: QuizRepository) {

    fun list(): List<QuizSummary> = repository.all().map {
        QuizSummary(it.id, it.title, it.description, it.category, it.defaultSeconds, it.items.size, it.map, it.variantOf)
    }

    /** Only labels are exposed; answers stay on the server until guessed or revealed. */
    fun details(id: String): QuizDetails = get(id).let { q ->
        QuizDetails(q.id, q.title, q.description, q.defaultSeconds, q.map,
            q.items.mapIndexed { i, item -> QuizSlot(i, item.label, item.region, item.groups) })
    }

    fun guess(id: String, req: GuessRequest): GuessResponse {
        val key = normalize(req.answer)
        if (key.isEmpty()) return GuessResponse(null, null)
        val items = get(id).items
        val index = items.indices.firstOrNull { i ->
            i !in req.found && (listOf(items[i].answer) + items[i].aliases).any { normalize(it) == key }
        }
        return GuessResponse(index, index?.let { items[it].answer })
    }

    fun reveal(id: String): List<RevealedAnswer> =
        get(id).items.mapIndexed { i, item -> RevealedAnswer(i, item.answer) }

    fun get(id: String): QuizDefinition = repository.find(id) ?: throw QuizNotFoundException()
}
