package quizzes.quiz

import java.text.Normalizer

private val diacritics = Regex("\\p{M}")
private val nonAlphanumeric = Regex("[^a-z0-9]")

/** Canonical form used to compare answers: ignores case, accents, spaces and punctuation. */
fun normalize(s: String): String =
    Normalizer.normalize(s, Normalizer.Form.NFD)
        .replace(diacritics, "")
        .replace('ı', 'i')
        .lowercase()
        .replace(nonAlphanumeric, "")
