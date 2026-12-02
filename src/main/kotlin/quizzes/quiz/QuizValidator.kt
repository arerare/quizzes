package quizzes.quiz

private val slug = Regex("[a-z0-9-]+")

/** Startup validation of quiz files; throws IllegalArgumentException with a message naming the file. */
object QuizValidator {

    fun validate(q: QuizDefinition, file: String?) {
        require(q.id.matches(slug)) { "$file: id must be lowercase letters, digits or '-'" }
        require(q.items.isNotEmpty()) { "$file: quiz has no items" }
        if (q.map != null) {
            require(q.map.matches(slug)) { "$file: invalid map name" }
            require(q.items.all { it.region != null }) { "$file: every item needs a region when a map is set" }
            val regions = q.items.map { it.region }
            require(regions.size == regions.toSet().size) { "$file: duplicate regions" }
        }
        val perItem = q.items.map { item -> (listOf(item.answer) + item.aliases).map(::normalize).toSet() }
        require(perItem.none { "" in it }) { "$file: empty answer" }
        val all = perItem.flatten()
        require(all.size == all.toSet().size) { "$file: the same answer/alias is used by more than one item" }
    }

    fun validateUniqueIds(all: List<QuizDefinition>) {
        val dupes = all.groupBy { it.id }.filterValues { it.size > 1 }.keys
        require(dupes.isEmpty()) { "Duplicate quiz ids: $dupes" }
    }
}
