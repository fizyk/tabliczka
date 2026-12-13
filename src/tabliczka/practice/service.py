"""Asking a drill's questions, scoring the answers and summing the scores."""

from collections.abc import Iterator, Sequence
from itertools import count
from random import choice

from tabliczka.exercises.models import Operation, Question
from tabliczka.practice.models import Score, Scoreboard, Summary


def check_drill(
    operations: Sequence[Operation],
    *,
    largest_number: int | None,
    largest_factor: int | None,
    question_count: int | None,
) -> None:
    """Reject a drill that could not ask its questions, or would ignore a limit."""
    if not operations:
        raise ValueError("A drill needs operation ids. Give at least one.")
    too_small_for = [
        operation
        for operation in operations
        if largest_number is not None
        and largest_number < operation.smallest_largest_number
    ]
    if too_small_for:
        smallest_allowed = max(
            operation.smallest_largest_number for operation in too_small_for
        )
        raise ValueError(
            f"The largest_number {largest_number} is too small for operation ids "
            f"{[operation.id for operation in too_small_for]}. "
            f"Give {smallest_allowed} or more, or None."
        )
    if largest_factor is not None:
        check_largest_factor(operations, largest_factor)
    if question_count is not None and question_count < 1:
        raise ValueError(
            f"The question_count {question_count} is below 1. Give 1 or more, or None."
        )


def check_largest_factor(operations: Sequence[Operation], largest_factor: int) -> None:
    """Reject a largest factor no operation has factors for, or one too small."""
    smallest_largest_factors = {
        operation.id: operation.smallest_largest_factor
        for operation in operations
        if operation.smallest_largest_factor is not None
    }
    if not smallest_largest_factors:
        raise ValueError(
            f"The largest_factor {largest_factor} limits none of the operation ids "
            f"{[operation.id for operation in operations]}. "
            "Give None, or add an operation with factors."
        )
    too_small_for = {
        operation_id: smallest
        for operation_id, smallest in smallest_largest_factors.items()
        if largest_factor < smallest
    }
    if too_small_for:
        raise ValueError(
            f"The largest_factor {largest_factor} is too small for operation ids "
            f"{list(too_small_for)}. "
            f"Give {max(too_small_for.values())} or more, or None."
        )


def ask_questions(
    operations: Sequence[Operation],
    *,
    largest_number: int | None,
    largest_factor: int | None,
    question_count: int | None,
) -> Iterator[Question]:
    """Yield questions about random operations, ``question_count`` of them if set.

    Each operation uses ``largest_number``, or its own default when it is not given,
    and ``largest_factor``.
    """
    for _ in count() if question_count is None else range(question_count):
        operation = choice(operations)
        yield operation.generate(
            operation.default_largest_number
            if largest_number is None
            else largest_number,
            largest_factor=largest_factor,
        )


def check_answer(
    scoreboard: Scoreboard,
    question: Question,
    given_answer: int,
    *,
    given_remainder: int | None,
) -> bool:
    """Record and return whether the given answer and remainder are right.

    Reject a remainder for a question with none, and no remainder for one with one.
    """
    if question.remainder is None and given_remainder is not None:
        raise ValueError(
            f"The question {question.expression} has no remainder. "
            "Give None as given_remainder."
        )
    if question.remainder is not None and given_remainder is None:
        raise ValueError(
            f"The question {question.expression} asks for a remainder. "
            "Give given_remainder as a whole number."
        )
    correct = (given_answer, given_remainder) == (question.answer, question.remainder)
    scoreboard.record(question.operation_id, correct=correct)
    return correct


def summarise(scoreboard: Scoreboard, operations: Sequence[Operation]) -> Summary:
    """Return each operation's score and their total."""
    scores = {operation.id: scoreboard.score(operation.id) for operation in operations}
    total = Score(
        correct=sum(score.correct for score in scores.values()),
        wrong=sum(score.wrong for score in scores.values()),
    )
    return Summary(total, scores)
