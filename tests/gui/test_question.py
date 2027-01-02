"""Tests for the question page."""

from collections.abc import Iterator

import pytest
from PySide6.QtCore import QLocale, QPoint, Qt
from PySide6.QtWidgets import QWidget
from pytestqt.qtbot import QtBot

from tabliczka.exercises.models import FactorOperationLimits, OperationLimits, Question
from tabliczka.exercises.service import DIVIDE_WITH_REMAINDER
from tabliczka.practice import Drill
from tabliczka.practice.models import Score
from tabliczka.ui.gui.appearance import STYLESHEET
from tabliczka.ui.gui.notebook_paper import PAGE_COLUMNS, SQUARE_SIZE
from tabliczka.ui.gui.pages.question import QuestionPage


@pytest.fixture
def english_locale() -> Iterator[None]:
    """Use a locale whose group separator is a comma."""
    default = QLocale()
    QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))
    yield
    QLocale.setDefault(default)


@pytest.fixture
def division_with_remainder_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every question ``3:2``, answered 1 with a remainder of 1."""
    monkeypatch.setattr(
        "tabliczka.practice.service.choice", lambda operations: DIVIDE_WITH_REMAINDER
    )
    monkeypatch.setattr("tabliczka.exercises.service.randint", lambda low, high: low)
    monkeypatch.setattr("tabliczka.exercises.service.choice", lambda pairs: pairs[0])


@pytest.mark.parametrize(("typed", "correct"), [("2", True), ("4", False)])
def test_question_page__answered(
    qtbot: QtBot, addition_only: None, typed: str, *, correct: bool
) -> None:
    """Each scored answer is reported with its question and whether it was correct."""
    # Given
    page = QuestionPage(Drill({"add": OperationLimits()}))
    qtbot.addWidget(page)
    question = page.question
    qtbot.keyClicks(page.given_answer, typed)

    # When
    with qtbot.waitSignal(page.answered) as answered:
        qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)

    # Then
    assert answered.args == [question, correct]
    assert page.given_answer.text() == ""


@pytest.mark.parametrize("typed", ["", "-", "dwa", "1,00"])
def test_question_page__ignores(
    qtbot: QtBot, addition_only: None, english_locale: None, typed: str
) -> None:
    """Enter does nothing until a whole number is typed."""
    # Given
    page = QuestionPage(Drill({"add": OperationLimits()}))
    qtbot.addWidget(page)
    page.given_answer.setText(typed)

    # When / Then
    with qtbot.assertNotEmitted(page.answered):
        qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)
    assert page.drill.summary().total == Score()


def test_question_page__finished(qtbot: QtBot, addition_only: None) -> None:
    """The page finishes after the drill's last question."""
    # Given
    page = QuestionPage(Drill({"add": OperationLimits()}, question_count=1))
    qtbot.addWidget(page)
    qtbot.keyClicks(page.given_answer, "2")

    # When / Then
    with qtbot.waitSignal(page.finished):
        qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)


def test_question_page__no_remainder_field(qtbot: QtBot, addition_only: None) -> None:
    """A question answered with one number shows no remainder field."""
    # When
    page = QuestionPage(Drill({"add": OperationLimits()}))
    qtbot.addWidget(page)

    # Then
    assert page.given_remainder.isHidden()
    assert page.remainder_label.isHidden()


@pytest.mark.parametrize(("typed_remainder", "correct"), [("1", True), ("0", False)])
def test_question_page__answered_with_remainder(
    qtbot: QtBot,
    division_with_remainder_only: None,
    typed_remainder: str,
    *,
    correct: bool,
) -> None:
    """A division with remainder is scored once both fields hold a whole number."""
    # Given
    page = QuestionPage(Drill({"division_with_remainder": FactorOperationLimits()}))
    qtbot.addWidget(page)
    question = page.question
    page.given_answer.setText("1")
    page.given_remainder.setText(typed_remainder)

    # When
    with qtbot.waitSignal(page.answered) as answered:
        qtbot.keyClick(page.given_remainder, Qt.Key.Key_Return)

    # Then
    assert not page.given_remainder.isHidden()
    assert answered.args == [question, correct]
    assert (page.given_answer.text(), page.given_remainder.text()) == ("", "")


def test_question_page__waits_for_remainder(
    qtbot: QtBot, division_with_remainder_only: None
) -> None:
    """Enter after the quotient alone does not score the answer."""
    # Given
    page = QuestionPage(Drill({"division_with_remainder": FactorOperationLimits()}))
    qtbot.addWidget(page)
    page.given_answer.setText("1")

    # When / Then
    with qtbot.assertNotEmitted(page.answered):
        qtbot.keyClick(page.given_answer, Qt.Key.Key_Return)
    assert page.drill.summary().total == Score()


def test_question_page__answer_button(qtbot: QtBot, addition_only: None) -> None:
    """The answer button scores the typed answer and asks the next question."""
    # Given
    page = QuestionPage(Drill({"add": OperationLimits()}))
    qtbot.addWidget(page)
    question = page.question
    qtbot.keyClicks(page.given_answer, "2")

    # When
    with qtbot.waitSignal(page.answered) as answered:
        qtbot.mouseClick(page.answer_button, Qt.MouseButton.LeftButton)

    # Then
    assert answered.args == [question, True]
    assert page.given_answer.text() == ""
    assert page.question is not question


def test_question_page__answer_button_ignores_empty_field(
    qtbot: QtBot, addition_only: None
) -> None:
    """The answer button does nothing and focuses the field until it is filled."""
    # Given
    page = QuestionPage(Drill({"add": OperationLimits()}))
    qtbot.addWidget(page)
    page.stop_button.setFocus()

    # When / Then
    with qtbot.assertNotEmitted(page.answered):
        qtbot.mouseClick(page.answer_button, Qt.MouseButton.LeftButton)
    assert page.focusWidget() is page.given_answer
    assert page.drill.summary().total == Score()


def test_question_page__answer_button_waits_for_remainder(
    qtbot: QtBot, division_with_remainder_only: None
) -> None:
    """The answer button after the quotient alone focuses the remainder field."""
    # Given
    page = QuestionPage(Drill({"division_with_remainder": FactorOperationLimits()}))
    qtbot.addWidget(page)
    page.given_answer.setText("1")

    # When / Then
    with qtbot.assertNotEmitted(page.answered):
        qtbot.mouseClick(page.answer_button, Qt.MouseButton.LeftButton)
    assert page.focusWidget() is page.given_remainder
    assert page.drill.summary().total == Score()


def test_question_page__answer_button_finishes(
    qtbot: QtBot, addition_only: None
) -> None:
    """The answer button on the last question reports it, then finishes."""
    # Given
    page = QuestionPage(Drill({"add": OperationLimits()}, question_count=1))
    qtbot.addWidget(page)
    qtbot.keyClicks(page.given_answer, "2")

    # When / Then
    with (
        qtbot.waitSignal(page.answered),
        qtbot.waitSignal(page.finished),
    ):
        qtbot.mouseClick(page.answer_button, Qt.MouseButton.LeftButton)


def shown_page(qtbot: QtBot, question: Question | None = None) -> QuestionPage:
    """Return a shown page of an addition drill, asking ``question`` if given."""
    page = QuestionPage(Drill({"add": OperationLimits()}))
    qtbot.addWidget(page)
    page.setStyleSheet(STYLESHEET)
    if question is not None:
        page.show_question(question)
    page.show()
    page.squares.activate()
    return page


def place(page: QuestionPage, widget: QWidget) -> tuple[int, int, int, int]:
    """Return the widget's left, top, right and bottom edges on the page."""
    top_left = widget.mapTo(page, QPoint(0, 0))
    return (
        top_left.x(),
        top_left.y(),
        top_left.x() + widget.width(),
        top_left.y() + widget.height(),
    )


@pytest.mark.parametrize(
    ("question_count", "first", "second"),
    [(20, "Pytanie 1 z 20", "Pytanie 2 z 20"), (None, "Pytanie 1", "Pytanie 2")],
)
def test_question_page__progress(
    qtbot: QtBot,
    addition_only: None,
    question_count: int | None,
    first: str,
    second: str,
) -> None:
    """The top line counts the questions, out of their number when there is one."""
    # Given
    drill = Drill({"add": OperationLimits()}, question_count=question_count)
    page = QuestionPage(drill)
    qtbot.addWidget(page)
    assert page.progress_label.text() == first

    # When
    page.given_answer.setText("2")
    page.answer_button.click()

    # Then
    assert page.progress_label.text() == second


@pytest.mark.parametrize(
    ("expression", "cells", "widths"),
    [
        ("42×7", ["4", "2", "×", "7", "="], [40, 40, 80, 40, 80]),
        ("31²", ["3", "1", "²", "="], [40, 40, 40, 80]),
    ],
)
def test_question_page__digits(
    qtbot: QtBot,
    addition_only: None,
    expression: str,
    cells: list[str],
    widths: list[int],
) -> None:
    """Digits stand together and signs apart, also after a longer question."""
    # Given
    page = shown_page(qtbot, Question("1000:1000", 1, "division"))

    # When
    page.show_question(Question(expression, 1, "multiplication"))
    page.squares.activate()

    # Then
    shown = [cell for cell in page.question_digits.cells if cell.isVisible()]
    assert [cell.text() for cell in shown] == cells
    edges = [place(page, cell) for cell in shown]
    assert [
        (left, right - left, bottom - top) for left, top, right, bottom in edges
    ] == [(sum(widths[:index]), width, 80) for index, width in enumerate(widths)]


@pytest.mark.parametrize(
    "question",
    [
        Question("1+1", 2, "add"),
        Question("1000:1000", 1, "division"),
        Question("1000:999", 1, "division_with_remainder", remainder=1),
    ],
)
def test_question_page__answer_after_question(
    qtbot: QtBot, addition_only: None, question: Question
) -> None:
    """The field, always as wide, follows the question and fits on the page.

    The second field and the button stand below it.
    """
    # When
    page = shown_page(qtbot, question)

    # Then
    left, top, right, bottom = place(page, page.given_answer)
    assert left == place(page, page.question_digits)[2]
    assert right - left == 5 * SQUARE_SIZE
    assert right <= PAGE_COLUMNS * SQUARE_SIZE
    assert page.width() == PAGE_COLUMNS * SQUARE_SIZE
    assert place(page, page.answer_button)[::2] == (left, right)
    assert place(page, page.answer_button)[1] > bottom
    if question.remainder is not None:
        assert place(page, page.given_remainder)[::2] == (left, right)
        assert place(page, page.remainder_label)[2] == left


def test_question_page__four_digits(qtbot: QtBot, addition_only: None) -> None:
    """An answer takes no more digits than the largest one the limits allow."""
    # Given
    page = shown_page(qtbot)

    # When
    qtbot.keyClicks(page.given_answer, "10000")

    # Then
    assert page.given_answer.text() == "1000"


def test_question_page__tab_order(
    qtbot: QtBot, division_with_remainder_only: None
) -> None:
    """Tab moves through the fields, then the answer button, then the stop button."""
    # Given
    page = QuestionPage(Drill({"division_with_remainder": FactorOperationLimits()}))
    qtbot.addWidget(page)
    page.show()
    page.given_answer.setFocus()

    # When / Then
    for widget in (page.given_remainder, page.answer_button, page.stop_button):
        qtbot.keyClick(page.focusWidget(), Qt.Key.Key_Tab)
        assert page.focusWidget() is widget
