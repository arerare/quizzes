package quizzes

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication

@SpringBootApplication
class QuizzesApplication

fun main(args: Array<String>) {
    runApplication<QuizzesApplication>(*args)
}
