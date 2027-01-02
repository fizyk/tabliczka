"""Polish copy the window shows: headings, progress, question and feedback."""

from tabliczka.exercises.models import Question
from tabliczka.practice.models import Score

OPERATION_HEADINGS_BY_ID = {
    "add": "Dodawanie",
    "subtract": "Odejmowanie",
    "multiplication": "Mnożenie",
    "division": "Dzielenie",
    "division_with_remainder": "Dzielenie z resztą",
    "square": "Kwadraty",
    "cube": "Sześciany",
}

CORRECT_FEEDBACK = "Dobrze!"
REMAINDER_WORD = "reszty"
SUMMARY_HEADING = "Twój wynik to:"


def progress_text(number: int, question_count: int | None) -> str:
    """Return which question is asked, and of how many when the drill has a number."""
    if question_count is None:
        return f"Pytanie {number}"
    return f"Pytanie {number} z {question_count}"


def question_text(question: Question) -> str:
    """Return the question as asked: the expression and an equals sign."""
    return f"{question.expression}="


def answer_text(question: Question) -> str:
    """Return the correct answer as said aloud, with the remainder when it has one."""
    if question.remainder is None:
        return str(question.answer)
    return f"{question.answer} {REMAINDER_WORD} {question.remainder}"


def wrong_feedback(question: Question) -> str:
    """Return the feedback on a wrong answer, with the correct one."""
    return f"Niestety, źle, prawidłowy wynik to {answer_text(question)}."


def correct_count(score: Score) -> str:
    """Return the line with the number of correct answers."""
    return f"{score.correct} - dobrze"


def wrong_count(score: Score) -> str:
    """Return the line with the number of wrong answers."""
    return f"{score.wrong} - źle"
