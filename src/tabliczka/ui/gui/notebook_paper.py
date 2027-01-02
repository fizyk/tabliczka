"""The squared paper the pages lie on, and the layout that follows its squares."""

from PySide6.QtGui import QColor, QPainter, QPaintEvent
from PySide6.QtWidgets import QGridLayout, QWidget

from tabliczka.ui.gui.appearance import GRID_COLOUR, MARGIN_LINE_COLOUR, PAPER_COLOUR

SQUARE_SIZE = 40
MARGIN_LINE_LEFT = 3 * SQUARE_SIZE
MARGIN_LINE_WIDTH = 2
# The width of every page, enough for the longest question and its answer field.
PAGE_COLUMNS = 25


class NotebookPaper(QWidget):
    """Squared paper with a margin line on the left."""

    def paintEvent(self, event: QPaintEvent) -> None:
        """Draw the paper, its squares and the margin line."""
        with QPainter(self) as painter:
            painter.fillRect(self.rect(), QColor(PAPER_COLOUR))
            painter.setPen(QColor(GRID_COLOUR))
            for left in range(0, self.width(), SQUARE_SIZE):
                painter.drawLine(left, 0, left, self.height())
            for top in range(0, self.height(), SQUARE_SIZE):
                painter.drawLine(0, top, self.width(), top)
            painter.fillRect(
                MARGIN_LINE_LEFT,
                0,
                MARGIN_LINE_WIDTH,
                self.height(),
                QColor(MARGIN_LINE_COLOUR),
            )


class SquaresLayout(QGridLayout):
    """Lays widgets out on whole squares of the notebook paper."""

    def __init__(self, parent: QWidget, *, rows: int, columns: int) -> None:
        """Keep the squares in the top left corner, leaving spare space after them."""
        super().__init__(parent)
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(0)
        for row in range(rows):
            self.setRowMinimumHeight(row, SQUARE_SIZE)
        for column in range(columns):
            self.setColumnMinimumWidth(column, SQUARE_SIZE)
        self.setRowStretch(rows, 1)
        self.setColumnStretch(columns, 1)

    def place(
        self, widget: QWidget, *, row: int, column: int, columns: int, rows: int = 1
    ) -> None:
        """Put the widget on the given squares, filling them exactly.

        A widget already placed moves there.
        """
        self.removeWidget(widget)
        widget.setFixedSize(columns * SQUARE_SIZE, rows * SQUARE_SIZE)
        self.addWidget(widget, row, column, rows, columns)
