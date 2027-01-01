"""The squared paper the pages lie on."""

from PySide6.QtGui import QColor, QPainter, QPaintEvent
from PySide6.QtWidgets import QWidget

from tabliczka.ui.gui.appearance import GRID_COLOUR, MARGIN_LINE_COLOUR, PAPER_COLOUR

SQUARE_SIZE = 40
MARGIN_LINE_LEFT = 3 * SQUARE_SIZE
MARGIN_LINE_WIDTH = 2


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
