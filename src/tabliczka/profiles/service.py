"""Keeping the profile in the user account's app data folder."""

from pathlib import Path

from platformdirs import user_config_dir

from tabliczka.core.constants import APPLICATION_NAME
from tabliczka.profiles.models import Profile
from tabliczka.profiles.repository import ProfileRepository

PROFILE_FILE_NAME = "profile.json"


def profile_path() -> Path:
    """Return the path of the profile file in the user account's app data folder."""
    return Path(
        user_config_dir(APPLICATION_NAME, appauthor=False, roaming=True)
    ).joinpath(PROFILE_FILE_NAME)


def load_profile() -> Profile:
    """Return the saved profile, or an empty one when none is saved.

    Reject a profile file that cannot be read back as a profile.
    """
    path = profile_path()
    try:
        return ProfileRepository(path).read()
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(
            f"The profile file {path} cannot be read ({error!r}). "
            "Delete it to start with no saved profile."
        ) from error


def save_profile(profile: Profile) -> None:
    """Save the profile, replacing the one saved before."""
    ProfileRepository(profile_path()).write(profile)
