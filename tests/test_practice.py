"""Tests for drills and their scores."""

import pytest

from tabliczka.exercises.models import Question
from tabliczka.exercises.service import ADD, DIVIDE, SQUARE
from tabliczka.practice import Drill
from tabliczka.practice.models import Score, Scoreboard, Summary


def test_scoreboard() -> None:
    """The scoreboard counts each operation's answers."""
    # Given
    scoreboard = Scoreboard()

    # When
    scoreboard.record("add", correct=True)
    scoreboard.record("add", correct=False)
    scoreboard.record("subtract", correct=False)

    # Then
    assert scoreboard.score("add") == Score(correct=1, wrong=1)
    assert scoreboard.score("division") == Score()


def test_drill() -> None:
    """A drill starts with the operations whose ids it is given and no answers."""
    # When
    drill = Drill(
        ["division", "add"], largest_number=12, largest_factor=4, question_count=5
    )

    # Then
    assert drill.operations == [DIVIDE, ADD]
    assert (drill.largest_number, drill.largest_factor, drill.question_count) == (
        12,
        4,
        5,
    )
    assert drill.scoreboard.scores == {}


@pytest.mark.parametrize(
    ("operation_ids", "largest_number", "question_count", "message"),
    [
        ([], None, None, "A drill needs operation ids"),
        (
            ["add"],
            1,
            None,
            r"largest_number 1 is too small for operation ids \['add'\]\. Give 2",
        ),
        (
            ["multiplication", "subtract"],
            1,
            None,
            r"largest_number 1 is too small for operation ids \['subtract'\]\. Give 2",
        ),
        (["multiplication"], 0, None, r"operation ids \['multiplication'\]\. Give 1"),
        (["add"], None, 0, "question_count 0 is below 1"),
    ],
)
def test_drill__rejects(
    operation_ids: list[str],
    largest_number: int | None,
    question_count: int | None,
    message: str,
) -> None:
    """A drill with no operations, too small a largest number or no questions fails."""
    with pytest.raises(ValueError, match=message):
        Drill(
            operation_ids, largest_number=largest_number, question_count=question_count
        )


def test_drill__smallest_largest_number() -> None:
    """Multiplication and division accept 1 as the largest number."""
    # When
    drill = Drill(["multiplication", "division"], largest_number=1)

    # Then
    assert drill.largest_number == 1


@pytest.mark.parametrize(
    ("operation_ids", "largest_factor", "message"),
    [
        (
            ["add", "square"],
            3,
            r"largest_factor 3 limits none of the operation ids \['add', 'square'\]",
        ),
        (
            ["multiplication", "add"],
            0,
            r"largest_factor 0 is too small for operation ids \['multiplication'\]\. "
            "Give 1",
        ),
        (
            ["division", "division_with_remainder"],
            1,
            r"too small for operation ids \['division_with_remainder'\]\. Give 2",
        ),
    ],
)
def test_drill__rejects_largest_factor(
    operation_ids: list[str], largest_factor: int, message: str
) -> None:
    """A largest factor no operation uses, or one too small, fails."""
    with pytest.raises(ValueError, match=message):
        Drill(operation_ids, largest_factor=largest_factor)


@pytest.mark.parametrize(("question_count", "asked"), [(2, 2), (None, 50)])
def test_questions(
    monkeypatch: pytest.MonkeyPatch, question_count: int | None, asked: int
) -> None:
    """A drill asks ``question_count`` questions, or never stops without one."""
    # Given
    monkeypatch.setattr("tabliczka.practice.service.choice", lambda operations: ADD)
    questions = Drill(["add"], question_count=question_count).questions()

    # When
    taken = [question for question, _ in zip(questions, range(50), strict=False)]

    # Then
    assert len(taken) == asked


@pytest.mark.parametrize(
    ("largest_number", "upper_bounds"),
    [(None, [20, 10]), (49, [49, 7])],
)
def test_questions__largest_number(
    monkeypatch: pytest.MonkeyPatch, largest_number: int | None, upper_bounds: list[int]
) -> None:
    """Each operation uses ``largest_number`` when given, otherwise its default."""
    # Given
    operations = iter((ADD, SQUARE))
    monkeypatch.setattr(
        "tabliczka.practice.service.choice", lambda choices: next(operations)
    )
    asked_upper_bounds: list[int] = []

    def randint(low: int, high: int) -> int:
        asked_upper_bounds.append(high)
        return low

    monkeypatch.setattr("tabliczka.exercises.service.randint", randint)
    drill = Drill(["add", "square"], largest_number=largest_number, question_count=2)

    # When
    list(drill.questions())

    # Then
    assert [asked_upper_bounds[0], asked_upper_bounds[2]] == upper_bounds


def test_questions__largest_factor() -> None:
    """Questions keep their factors within ``largest_factor``."""
    # Given
    drill = Drill(
        ["multiplication"], largest_number=30, largest_factor=10, question_count=100
    )

    # When
    questions = list(drill.questions())

    # Then
    for question in questions:
        first, second = (int(factor) for factor in question.expression.split("x"))
        assert first <= 10 and second <= 10
        assert question.answer <= 30


@pytest.mark.parametrize(
    ("offset", "correct", "score"),
    [(0, True, Score(correct=1)), (1, False, Score(wrong=1))],
)
def test_check_answer(offset: int, *, correct: bool, score: Score) -> None:
    """An answer is checked against the question and counted for its operation."""
    # Given
    drill = Drill(["add"])
    question = ADD.generate(10)
    given_answer = question.answer + offset

    # When
    result = drill.check_answer(question, given_answer)

    # Then
    assert result is correct
    assert drill.scoreboard.score("add") == score


@pytest.mark.parametrize(
    ("given_answer", "given_remainder", "correct"),
    [(3, 2, True), (2, 2, False), (3, 1, False)],
)
def test_check_answer__remainder(
    given_answer: int, given_remainder: int, *, correct: bool
) -> None:
    """A division with remainder is right only with both the quotient and remainder."""
    # Given
    drill = Drill(["division_with_remainder"])
    question = Question("17:5", 3, "division_with_remainder", remainder=2)

    # When
    result = drill.check_answer(question, given_answer, given_remainder=given_remainder)

    # Then
    assert result is correct


@pytest.mark.parametrize(
    ("question", "given_remainder", "message"),
    [
        (
            Question("1+1", 2, "add"),
            0,
            r"The question 1\+1 has no remainder\. Give None as given_remainder\.",
        ),
        (
            Question("17:5", 3, "division_with_remainder", remainder=2),
            None,
            r"The question 17:5 asks for a remainder\. "
            r"Give given_remainder as a whole number\.",
        ),
    ],
)
def test_check_answer__rejects(
    question: Question, given_remainder: int | None, message: str
) -> None:
    """A remainder for a question with none, or none for one with one, is rejected."""
    # Given
    drill = Drill(["add", "division_with_remainder"])

    # When / Then
    with pytest.raises(ValueError, match=message):
        drill.check_answer(question, question.answer, given_remainder=given_remainder)
    assert drill.summary().total == Score()


def test_summary() -> None:
    """The summary sums the drill's scores and lists each operation's, in order."""
    # Given
    drill = Drill(["subtract", "add", "division"])
    drill.scoreboard.record("add", correct=True)
    drill.scoreboard.record("add", correct=False)
    drill.scoreboard.record("subtract", correct=False)
    drill.scoreboard.record("multiplication", correct=True)

    # When
    summary = drill.summary()

    # Then
    assert summary == Summary(
        total=Score(correct=1, wrong=2),
        scores={
            "subtract": Score(wrong=1),
            "add": Score(correct=1, wrong=1),
            "division": Score(),
        },
    )
    assert list(summary.scores) == ["subtract", "add", "division"]


def test_summary__keeps_scores_when_answers_follow() -> None:
    """A summary keeps the scores it was made with after more answers."""
    # Given
    drill = Drill(["add"])
    drill.check_answer(ADD.generate(10), 0)
    summary = drill.summary()

    # When
    drill.check_answer(ADD.generate(10), 0)

    # Then
    assert summary.scores == {"add": Score(wrong=1)}
    assert summary.total == Score(wrong=1)
