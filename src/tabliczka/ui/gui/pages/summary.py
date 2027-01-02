"""The page that shows a drill's summary."""

from PySide6.QtWidgets import QLabel, QPushButton, QWidget

from tabliczka.practice.models import Summary
from tabliczka.ui.gui.appearance import mark_main
from tabliczka.ui.gui.notebook_paper import PAGE_COLUMNS, SquaresLayout
from tabliczka.ui.gui.rich_text import summary_lines
from tabliczka.ui.gui.text import START_OVER_BUTTON_TEXT


class SummaryPage(QWidget):
    """Shows a drill's summary."""

    def __init__(self, summary: Summary) -> None:
        """Show the totals, then the score of each operation."""
        super().__init__()
        self.summary_labels = [QLabel(line) for line in summary_lines(summary)]
        self.start_over_button = QPushButton(START_OVER_BUTTON_TEXT)
        mark_main(self.start_over_button)

        button_row = len(self.summary_labels) + 1
        layout = SquaresLayout(self, rows=button_row + 3, columns=PAGE_COLUMNS)
        for row, label in enumerate(self.summary_labels):
            layout.place(label, row=row, column=0, columns=PAGE_COLUMNS)
        layout.place(
            self.start_over_button, row=button_row, column=0, columns=6, rows=2
        )
