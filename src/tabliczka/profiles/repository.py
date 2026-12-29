"""Reading and writing a profile as a JSON file."""

import json
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from tabliczka.exercises import get_operations
from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.profiles.models import Profile


class ProfileRepository:
    """A profile stored as a JSON file at one path."""

    def __init__(self, path: Path) -> None:
        """Use the file at ``path``."""
        self.path = path

    def read(self) -> Profile:
        """Return the stored profile, or an empty one when there is no file.

        A profile stored with one largest number and factor for the whole drill
        gives them to each of its operations.
        """
        try:
            text = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return Profile(name="", operation_limits={}, question_count=None)
        fields = json.loads(text)
        if not isinstance(fields, dict):
            raise TypeError("The profile is not an object.")
        if "operation_limits" in fields:
            fields["operation_limits"] = read_operation_limits(
                fields["operation_limits"]
            )
        else:
            fields["operation_limits"] = split_shared_limits(
                fields.pop("operation_ids"),
                largest_number=fields.pop("largest_number"),
                largest_factor=fields.pop("largest_factor", None),
            )
        return Profile(**fields)

    def write(self, profile: Profile) -> None:
        """Store the profile, creating its folder when missing.

        An interrupted write leaves the file stored before intact.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=self.path.parent, delete_on_close=False
        ) as temporary_file:
            temporary_file.write(json.dumps(asdict(profile), ensure_ascii=False))
            temporary_file.close()
            Path(temporary_file.name).replace(self.path)


def read_operation_limits(stored: Any) -> dict[str, OperationLimits]:
    """Return the stored limits of each operation, with a factor where one is stored."""
    if not isinstance(stored, dict):
        raise TypeError("operation_limits is not an object.")
    return {
        operation_id: FactorOperationLimits(**limits)
        if "largest_factor" in limits
        else OperationLimits(**limits)
        for operation_id, limits in stored.items()
    }


def split_shared_limits(
    operation_ids: list[str],
    *,
    largest_number: int | None,
    largest_factor: int | None,
) -> dict[str, OperationLimits]:
    """Return the drill's shared limits as each operation's own.

    Only an operation with factors takes the largest factor.
    """
    return {
        operation.id: OperationLimits(largest_number)
        if operation.smallest_largest_factor is None
        else FactorOperationLimits(largest_number, largest_factor)
        for operation in get_operations(operation_ids)
    }
