"""The current question in large digits, on the squares of the notebook paper."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from tabliczka.ui.gui.appearance import mark_digits
from tabliczka.ui.gui.notebook_paper import SQUARE_SIZE

DIGIT_ROWS = 2
# A sign's wider cell sets it apart from the numbers, whose digits stand together.
SIGNS = "+-×:="
SIGN_COLUMNS = 2
POWERS = "²³"


class QuestionDigits(QWidget):
    """Shows a text one character to a cell, one square wide, or two for a sign.

    A power stands at the left of its cell, next to its base.
    """

    def __init__(self) -> None:
        """Show no cells yet."""
        super().__init__()
        self.cells: list[QLabel] = []
        self.columns = 0
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(0)

    def show_text(self, text: str) -> None:
        """Show the text's characters, adding cells when there are too few."""
        while len(self.cells) < len(text):
            cell = QLabel()
            mark_digits(cell)
            self.cells.append(cell)
            self.row.addWidget(cell)
        self.columns = sum(map(cell_columns, text))
        for index, cell in enumerate(self.cells):
            character = text[index : index + 1]
            cell.setText(character)
            cell.setFixedSize(
                cell_columns(character) * SQUARE_SIZE, DIGIT_ROWS * SQUARE_SIZE
            )
            cell.setAlignment(
                Qt.AlignmentFlag.AlignVCenter
                | (
                    Qt.AlignmentFlag.AlignLeft
                    if character in POWERS
                    else Qt.AlignmentFlag.AlignHCenter
                )
            )
            cell.setVisible(bool(character))

    def text(self) -> str:
        """Return the shown text."""
        return "".join(cell.text() for cell in self.cells)


def cell_columns(character: str) -> int:
    """Return how many squares wide the character's cell is."""
    return SIGN_COLUMNS if character and character in SIGNS else 1
