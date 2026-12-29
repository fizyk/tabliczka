"""Reading and writing a profile as a JSON file."""

import json
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from pydantic import BaseModel, ConfigDict, TypeAdapter

from tabliczka.exercises import get_operations
from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.profiles.models import Profile


class StoredProfile(BaseModel):
    """The values a profile file holds, before each operation's limits are read."""

    model_config = ConfigDict(strict=True, extra="forbid")

    name: str
    operation_limits: dict[str, dict[str, Any]]
    question_count: int | None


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
        if isinstance(fields, dict) and "operation_ids" in fields:
            fields = split_shared_limits(fields)
        stored = StoredProfile.model_validate(fields)
        return Profile(
            stored.name,
            read_operation_limits(stored.operation_limits),
            stored.question_count,
        )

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


def read_operation_limits(
    stored: dict[str, dict[str, Any]],
) -> dict[str, OperationLimits]:
    """Return the stored limits of each operation, as the type the operation takes."""
    operation_limits = {}
    for operation in get_operations(list(stored)):
        limits_type = (
            OperationLimits
            if operation.smallest_largest_factor is None
            else FactorOperationLimits
        )
        # Strict validation makes a dataclass from JSON, but not from a dict.
        operation_limits[operation.id] = TypeAdapter(limits_type).validate_json(
            json.dumps(stored[operation.id]), strict=True, extra="forbid"
        )
    return operation_limits


def split_shared_limits(fields: dict[str, Any]) -> dict[str, Any]:
    """Return a file's fields with its shared limits as each operation's own.

    Only an operation with factors takes the largest factor.
    """
    fields = dict(fields)
    operations = get_operations(fields.pop("operation_ids"))
    largest_number = fields.pop("largest_number")
    largest_factor = fields.pop("largest_factor", None)
    fields["operation_limits"] = {
        operation.id: {"largest_number": largest_number}
        if operation.smallest_largest_factor is None
        else {"largest_number": largest_number, "largest_factor": largest_factor}
        for operation in operations
    }
    return fields
