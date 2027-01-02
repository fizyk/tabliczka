"""The page that asks a drill's questions one at a time."""

from PySide6.QtCore import QLocale, Qt, Signal
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QLabel,
    QLineEdit,
    QPushButton,
    QWidget,
)

from tabliczka.core.constants import LARGEST_NUMBER_LIMIT
from tabliczka.exercises.models import Question
from tabliczka.practice import Drill
from tabliczka.ui.gui.appearance import mark_digits, mark_main
from tabliczka.ui.gui.notebook_paper import (
    PAGE_COLUMNS,
    SquaresLayout,
)
from tabliczka.ui.gui.question_digits import DIGIT_ROWS, QuestionDigits
from tabliczka.ui.gui.text import ANSWER_BUTTON_TEXT, STOP_BUTTON_TEXT
from tabliczka.ui.text import REMAINDER_WORD, progress_text, question_text

ANSWER_COLUMNS = 5
ANSWER_LENGTH = len(str(LARGEST_NUMBER_LIMIT))
REMAINDER_LABEL_COLUMNS = 2
STOP_COLUMNS = 4


def answer_field() -> QLineEdit:
    """Return a field for a whole number, in digits as large as the question's."""
    field = QLineEdit()
    field.setMaxLength(ANSWER_LENGTH)
    field.setValidator(whole_number_validator(field))
    mark_digits(field)
    return field


def whole_number_validator(parent: QWidget) -> QIntValidator:
    """Return a validator of whole numbers typed without group separators."""
    validator = QIntValidator(parent)
    locale = validator.locale()
    locale.setNumberOptions(QLocale.NumberOption.RejectGroupSeparator)
    validator.setLocale(locale)
    return validator


class QuestionPage(QWidget):
    """Asks a drill's questions one at a time.

    Reports each scored answer with ``answered``: the question and whether the
    answer was correct. A division with remainder asks for the remainder in a
    second field.
    """

    answered = Signal(Question, bool)
    finished = Signal()

    def __init__(self, drill: Drill) -> None:
        """Ask the drill's first question."""
        super().__init__()
        self.drill = drill
        self.questions = drill.questions()
        self.question_number = 0
        self.progress_label = QLabel()
        self.question_digits = QuestionDigits()
        self.given_answer = answer_field()
        self.remainder_label = QLabel(REMAINDER_WORD)
        self.given_remainder = answer_field()
        self.answer_button = QPushButton(ANSWER_BUTTON_TEXT)
        mark_main(self.answer_button)
        self.stop_button = QPushButton(STOP_BUTTON_TEXT)

        self.remainder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.squares = SquaresLayout(self, rows=12, columns=PAGE_COLUMNS)
        self.squares.place(
            self.progress_label,
            row=0,
            column=0,
            columns=PAGE_COLUMNS - STOP_COLUMNS,
        )
        self.squares.place(
            self.stop_button,
            row=0,
            column=PAGE_COLUMNS - STOP_COLUMNS,
            columns=STOP_COLUMNS,
            rows=2,
        )
        self.show_question(next(self.questions))
        self.setTabOrder(self.given_answer, self.given_remainder)
        self.setTabOrder(self.given_remainder, self.answer_button)
        self.setTabOrder(self.answer_button, self.stop_button)

        self.given_answer.returnPressed.connect(self.submit)
        self.given_remainder.returnPressed.connect(self.submit)
        self.answer_button.clicked.connect(self.submit)
        self.stop_button.clicked.connect(lambda: self.finished.emit())

    def asks_remainder(self) -> bool:
        """Return whether the current question asks for a remainder."""
        return self.question.remainder is not None

    def show_question(self, question: Question) -> None:
        """Show the next question and its number.

        The remainder field shows only when the question asks for one.
        """
        self.question = question
        self.question_number += 1
        self.progress_label.setText(
            progress_text(self.question_number, self.drill.question_count)
        )
        self.question_digits.show_text(question_text(question))
        self.place_answer()
        self.remainder_label.setVisible(self.asks_remainder())
        self.given_remainder.setVisible(self.asks_remainder())

    def place_answer(self) -> None:
        """Put the answer field right after the question, the rest below the field."""
        answer_column = self.question_digits.columns
        self.squares.place(
            self.question_digits,
            row=3,
            column=0,
            columns=answer_column,
            rows=DIGIT_ROWS,
        )
        self.squares.place(
            self.given_answer,
            row=3,
            column=answer_column,
            columns=ANSWER_COLUMNS,
            rows=2,
        )
        self.squares.place(
            self.remainder_label,
            row=6,
            column=answer_column - REMAINDER_LABEL_COLUMNS,
            columns=REMAINDER_LABEL_COLUMNS,
            rows=2,
        )
        self.squares.place(
            self.given_remainder,
            row=6,
            column=answer_column,
            columns=ANSWER_COLUMNS,
            rows=2,
        )
        self.squares.place(
            self.answer_button,
            row=9,
            column=answer_column,
            columns=ANSWER_COLUMNS,
            rows=2,
        )

    def submit(self) -> None:
        """Score the typed answer, then ask the next question or finish.

        Until every field the question asks for holds a whole number, move to the
        first one that does not.
        """
        fields = [self.given_answer]
        if self.asks_remainder():
            fields.append(self.given_remainder)
        unanswered_field = next(
            (field for field in fields if not field.hasAcceptableInput()), None
        )
        if unanswered_field is not None:
            unanswered_field.setFocus()
            return
        correct = self.drill.check_answer(
            self.question,
            int(self.given_answer.text()),
            given_remainder=(
                int(self.given_remainder.text()) if self.asks_remainder() else None
            ),
        )
        self.answered.emit(self.question, correct)
        self.given_answer.clear()
        self.given_remainder.clear()
        question = next(self.questions, None)
        if question is None:
            self.finished.emit()
            return
        self.show_question(question)
        self.given_answer.setFocus()
