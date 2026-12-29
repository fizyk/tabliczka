"""Tests for keeping the learner's profile between runs."""

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from tabliczka.exercises.models import FactorOperationLimits, OperationLimits
from tabliczka.profiles import load_profile, save_profile
from tabliczka.profiles.models import Profile


@pytest.mark.parametrize(
    "profile",
    [
        Profile(
            "Ala",
            {"add": OperationLimits(100), "division": FactorOperationLimits(30, 4)},
            question_count=5,
        ),
        Profile(
            "Łucja",
            {
                "subtract": OperationLimits(),
                "multiplication": FactorOperationLimits(),
            },
            question_count=None,
        ),
    ],
)
def test_save_profile(app_data_folder: Path, profile: Profile) -> None:
    """A saved profile is loaded back from the app data folder."""
    # Given
    save_profile(Profile("Olek", {"add": OperationLimits()}, question_count=None))

    # When
    save_profile(profile)

    # Then
    assert (app_data_folder / "profile.json").is_file()
    assert load_profile() == profile


def test_save_profile__interrupted(
    monkeypatch: pytest.MonkeyPatch, app_data_folder: Path
) -> None:
    """A save that does not finish leaves only the profile saved before."""
    # Given
    saved = Profile("Ala", {"add": OperationLimits()}, question_count=None)
    save_profile(saved)
    monkeypatch.setattr(
        Path, "replace", MagicMock(spec=Path.replace, side_effect=OSError)
    )

    # When
    with pytest.raises(OSError):
        save_profile(Profile("Olek", {"add": OperationLimits()}, question_count=None))

    # Then
    assert load_profile() == saved
    assert [file.name for file in app_data_folder.iterdir()] == ["profile.json"]


@pytest.mark.parametrize(
    ("limits", "largest_number", "largest_factor"),
    [
        ('"largest_number": 12, "largest_factor": 4', 12, 4),
        ('"largest_number": null, "largest_factor": null', None, None),
        ('"largest_number": 12', 12, None),
    ],
)
def test_load_profile__shared_limits(
    app_data_folder: Path,
    limits: str,
    largest_number: int | None,
    largest_factor: int | None,
) -> None:
    """Limits once shared by the drill load as each operation's own."""
    # Given
    operation_ids = [
        "add",
        "subtract",
        "multiplication",
        "division",
        "division_with_remainder",
        "square",
        "cube",
    ]
    app_data_folder.mkdir()
    (app_data_folder / "profile.json").write_text(
        f'{{"name": "Ala", "operation_ids": {json.dumps(operation_ids)}, '
        f'{limits}, "question_count": 5}}',
        encoding="utf-8",
    )
    plain = OperationLimits(largest_number)
    factor = FactorOperationLimits(largest_number, largest_factor)

    # When / Then
    assert load_profile() == Profile(
        "Ala",
        {
            "add": plain,
            "subtract": plain,
            "multiplication": factor,
            "division": factor,
            "division_with_remainder": factor,
            "square": plain,
            "cube": plain,
        },
        question_count=5,
    )


def test_load_profile__empty() -> None:
    """Before the first save the profile has no name and no operations."""
    # When / Then
    assert load_profile() == Profile("", {}, question_count=None)


def stored(operation_limits: str, *, name: str = '"Ala"', count: str = "null") -> str:
    """Return the content of a profile file with the given JSON values."""
    return (
        f'{{"name": {name}, "operation_limits": {operation_limits}, '
        f'"question_count": {count}}}'
    )


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("{", "JSONDecodeError"),
        ("[]", "valid dictionary"),
        ('"text"', "valid dictionary"),
        ('{"name": "Ala"}', "Field required"),
        (
            '{"name": "Ala", "operation_ids": ["add"], "largest_number": null}',
            "question_count",
        ),
        (
            '{"name": "Ala", "operation_ids": ["power"], "largest_number": null, '
            '"question_count": null}',
            "Unknown operation ids",
        ),
        (
            '{"name": "Ala", "operation_ids": ["add", "add"], '
            '"largest_number": null, "question_count": null}',
            "repeated",
        ),
        (
            '{"name": "Ala", "operation_ids": ["multiplication"], '
            '"largest_number": null, "largest_factor": "3", "question_count": null}',
            "largest_factor",
        ),
        (stored("[]"), "operation_limits"),
        (stored('{"add": 12}'), "valid dictionary"),
        (stored('{"add": {"largest": 12}}'), "largest"),
        (stored('{"power": {}}'), "Unknown operation ids"),
        (stored("{}", name="12"), "name"),
        (stored("{}", count="1.5"), "question_count"),
        (stored("{}", count="true"), "question_count"),
        (stored('{"add": {"largest_number": "12"}}'), "largest_number"),
        (stored('{"division": {"largest_factor": "3"}}'), "largest_factor"),
        (stored('{"add": {"largest_factor": null}}'), "largest_factor"),
        (stored('{}, "operation": "add"'), "Extra inputs"),
    ],
)
def test_load_profile__rejects(
    app_data_folder: Path, content: str, message: str
) -> None:
    """A profile file that is not a profile is rejected, naming the file."""
    # Given
    app_data_folder.mkdir()
    (app_data_folder / "profile.json").write_text(content, encoding="utf-8")

    # When / Then
    with pytest.raises(ValueError, match="profile.json cannot be read") as error_info:
        load_profile()
    assert message in str(error_info.value)
