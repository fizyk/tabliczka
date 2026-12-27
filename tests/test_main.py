"""Tests for running the package as a program."""

import importlib.metadata
import runpy
from unittest.mock import MagicMock

import pytest

from tabliczka.ui.gui import application


def test_main_module(monkeypatch: pytest.MonkeyPatch) -> None:
    """The package opens the window when run as a program."""
    # Given
    main_mock = MagicMock(spec=application.main)
    monkeypatch.setattr(application, "main", main_mock)

    # When
    runpy.run_module("tabliczka", run_name="__main__")

    # Then
    main_mock.assert_called_once_with()


def test_entry_point() -> None:
    """The ``tabliczka`` command opens the window."""
    # Given
    entry_points = importlib.metadata.entry_points(group="gui_scripts")

    # When
    entry_point = entry_points["tabliczka"]

    # Then
    assert entry_point.load() is application.main
