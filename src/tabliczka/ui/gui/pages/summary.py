"""The page that shows a drill's summary."""

from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from tabliczka.practice.models import Summary
from tabliczka.ui.gui.rich_text import summary_html
from tabliczka.ui.gui.text import START_OVER_BUTTON_TEXT


class SummaryPage(QWidget):
    """Shows a drill's summary, above a button to start over."""

    def __init__(self, summary: Summary) -> None:
        """Show the totals, then the score of each operation."""
        super().__init__()
        self.summary_label = QLabel(summary_html(summary))
        self.start_over_button = QPushButton(START_OVER_BUTTON_TEXT)

        layout = QVBoxLayout(self)
        layout.addWidget(self.summary_label)
        layout.addWidget(self.start_over_button)
