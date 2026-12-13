"""The first page, asking for the learner's name and the drill."""

from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from tabliczka.exercises import get_operations
from tabliczka.profiles.models import Profile
from tabliczka.ui.gui.text import (
    DEFAULT_LARGEST_NUMBER_TEXT,
    LARGEST_FACTOR_LABEL,
    LARGEST_FACTOR_TOOLTIP,
    LARGEST_NUMBER_LABEL,
    NAME_LABEL,
    NO_LARGEST_FACTOR_TEXT,
    NO_QUESTION_COUNT_TEXT,
    OPERATIONS_LABEL,
    QUESTION_COUNT_LABEL,
    START_BUTTON_TEXT,
)
from tabliczka.ui.text import OPERATION_HEADINGS_BY_ID

LARGEST_NUMBER_LIMIT = 1000
QUESTION_COUNT_LIMIT = 1000


class StartPage(QWidget):
    """Asks for the learner's name and the drill.

    The drill is the operations, the largest number, the largest factor and the
    number of questions.
    """

    def __init__(self, profile: Profile) -> None:
        """Lay out the questions, showing the profile ready to change."""
        super().__init__()
        self.name = QLineEdit(profile.name)
        self.operation_boxes = {
            operation_id: QCheckBox(heading)
            for operation_id, heading in OPERATION_HEADINGS_BY_ID.items()
        }
        self.largest_number = QSpinBox()
        self.largest_number.setMaximum(LARGEST_NUMBER_LIMIT)
        self.largest_number.setSpecialValueText(DEFAULT_LARGEST_NUMBER_TEXT)
        self.largest_factor = QSpinBox()
        self.largest_factor.setMaximum(LARGEST_NUMBER_LIMIT)
        self.largest_factor.setSpecialValueText(NO_LARGEST_FACTOR_TEXT)
        self.largest_factor.setToolTip(LARGEST_FACTOR_TOOLTIP)
        self.question_count = QSpinBox()
        self.question_count.setMaximum(QUESTION_COUNT_LIMIT)
        self.question_count.setSpecialValueText(NO_QUESTION_COUNT_TEXT)
        self.question_count.setValue(profile.question_count or 0)
        self.start_button = QPushButton(START_BUTTON_TEXT)

        operations = QWidget()
        operations_layout = QVBoxLayout(operations)
        for operation_id, box in self.operation_boxes.items():
            box.setChecked(operation_id in profile.operation_ids)
            box.toggled.connect(self.update_limits)
            operations_layout.addWidget(box)
        layout = QFormLayout(self)
        layout.addRow(NAME_LABEL, self.name)
        layout.addRow(OPERATIONS_LABEL, operations)
        layout.addRow(LARGEST_NUMBER_LABEL, self.largest_number)
        layout.addRow(LARGEST_FACTOR_LABEL, self.largest_factor)
        layout.addRow(QUESTION_COUNT_LABEL, self.question_count)
        layout.addRow(self.start_button)

        self.name.textChanged.connect(self.update_limits)
        self.name.returnPressed.connect(self.start_button.click)
        self.update_limits()
        self.largest_number.setValue(profile.largest_number or 0)
        self.largest_factor.setValue(profile.largest_factor or 0)

    def profile(self) -> Profile:
        """Return the typed name and the chosen operations and limits."""
        return Profile(
            name=self.learner_name(),
            operation_ids=tuple(self.operation_ids()),
            largest_number=self.chosen_largest_number(),
            largest_factor=self.chosen_largest_factor(),
            question_count=self.chosen_question_count(),
        )

    def learner_name(self) -> str:
        """Return the typed name without surrounding spaces."""
        return self.name.text().strip()

    def operation_ids(self) -> list[str]:
        """Return the ids of the chosen operations."""
        return [
            operation_id
            for operation_id, box in self.operation_boxes.items()
            if box.isChecked()
        ]

    def chosen_largest_number(self) -> int | None:
        """Return the chosen largest number, or ``None`` for each operation's own."""
        value = self.largest_number.value()
        return None if value == self.largest_number.minimum() else value

    def chosen_largest_factor(self) -> int | None:
        """Return the chosen largest factor.

        Return ``None`` for no limit, or when no chosen operation has factors.
        """
        value = self.largest_factor.value()
        if (
            not self.largest_factor.isEnabled()
            or value == self.largest_factor.minimum()
        ):
            return None
        return value

    def chosen_question_count(self) -> int | None:
        """Return the chosen number of questions, or ``None`` for no limit."""
        return self.question_count.value() or None

    def update_limits(self) -> None:
        """Keep the largest number and factor within the chosen operations' limits.

        Allow a largest factor only when a chosen operation has factors, and starting
        only with a name and at least one operation.
        """
        operation_ids = self.operation_ids()
        operations = get_operations(operation_ids)
        keep_within(
            self.largest_number,
            [operation.smallest_largest_number for operation in operations],
        )
        smallest_largest_factors = [
            operation.smallest_largest_factor
            for operation in operations
            if operation.smallest_largest_factor is not None
        ]
        keep_within(self.largest_factor, smallest_largest_factors)
        self.largest_factor.setEnabled(bool(smallest_largest_factors))
        self.start_button.setEnabled(bool(self.learner_name() and operation_ids))


def keep_within(limit: QSpinBox, smallest_allowed: list[int]) -> None:
    """Raise a chosen limit to the largest of the smallest values the operations take.

    The box's minimum stays one below, standing for no chosen limit.
    """
    smallest = max(smallest_allowed, default=1)
    chosen = None if limit.value() == limit.minimum() else limit.value()
    limit.setMinimum(smallest - 1)
    limit.setValue(limit.minimum() if chosen is None else max(chosen, smallest))
