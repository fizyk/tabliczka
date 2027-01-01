"""Tests for the feedback and the summary as rich text."""

import pytest

from tabliczka.exercises.models import Question
from tabliczka.practice.models import Score, Summary
from tabliczka.ui.gui.rich_text import feedback_html, summary_html


@pytest.mark.parametrize(
    ("correct", "html"),
    [
        (True, '<span style="color: #1B2A5B">Dobrze!</span>'),
        (
            False,
            '<span style="color: #A84300">Niestety, źle, prawidłowy wynik to 2.</span>',
        ),
    ],
)
def test_feedback_html(*, correct: bool, html: str) -> None:
    """A correct answer is praised in green, a wrong one corrected in red."""
    # Given
    question = Question(expression="1+1", answer=2, operation_id="add")

    # When / Then
    assert feedback_html(question, correct=correct) == html


def test_feedback_html__remainder() -> None:
    """A wrong answer to a division with remainder is corrected with both numbers."""
    # Given
    question = Question("17:5", 3, "division_with_remainder", remainder=2)

    # When / Then
    assert feedback_html(question, correct=False) == (
        '<span style="color: #A84300">'
        "Niestety, źle, prawidłowy wynik to 3 reszty 2.</span>"
    )


def test_summary_html() -> None:
    """The summary shows the totals, then each operation's own score."""
    # Given
    summary = Summary(
        total=Score(correct=2, wrong=1),
        scores={"add": Score(correct=2), "subtract": Score(wrong=1)},
    )

    # When
    html = summary_html(summary)

    # Then
    assert html == (
        'Twój wynik to:<br><span style="color: #1B2A5B">2 - dobrze</span>'
        '<br><span style="color: #A84300">1 - źle</span>'
        '<hr>Dodawanie:<br><span style="color: #1B2A5B">2 - dobrze</span>'
        '<hr>Odejmowanie:<br><span style="color: #1B2A5B">0 - dobrze</span>'
        '<br><span style="color: #A84300">1 - źle</span>'
    )
