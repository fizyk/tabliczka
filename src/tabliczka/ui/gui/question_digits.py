"""The current question in large digits, one in each cell of the notebook paper."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from tabliczka.ui.gui.appearance import mark_digits
from tabliczka.ui.gui.notebook_paper import SQUARE_SIZE

# A cell is this many squares wide and high.
CELL_SQUARES = 2
POWERS = "²³"


class QuestionDigits(QWidget):
    """Shows a text one character to a cell.

    A power stands at the left of its cell, next to its base.
    """

    def __init__(self) -> None:
        """Show no cells yet."""
        super().__init__()
        self.cells: list[QLabel] = []
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(0)

    def show_text(self, text: str) -> None:
        """Show the text's characters, adding cells when there are too few."""
        while len(self.cells) < len(text):
            cell = QLabel()
            cell.setFixedSize(CELL_SQUARES * SQUARE_SIZE, CELL_SQUARES * SQUARE_SIZE)
            mark_digits(cell)
            self.cells.append(cell)
            self.row.addWidget(cell)
        for index, cell in enumerate(self.cells):
            character = text[index : index + 1]
            cell.setText(character)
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
