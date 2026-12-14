package quizzes.quiz

data class QuizSummary(val id: String, val title: String, val description: String, val category: String, val defaultSeconds: Int, val count: Int, val map: String?, val variantOf: String? = null)
data class QuizSlot(val index: Int, val label: String, val region: String?, val groups: List<String> = emptyList())
data class QuizDetails(val id: String, val title: String, val description: String, val defaultSeconds: Int, val map: String?, val slots: List<QuizSlot>)
data class RevealedAnswer(val index: Int, val answer: String)
data class GuessRequest(val answer: String, val found: List<Int> = emptyList())
data class GuessResponse(val index: Int?, val answer: String?)
