from __future__ import annotations

from pathlib import Path

import pandas as pd

from profiles import (
    AllergenProfile,
    BeersProfile,
    DatasetProfile,
    EudractProfile,
    FlightsProfile,
    HospitalProfile,
    RayyanProfile,
    TaxProfile,
)


PROFILES: list[DatasetProfile] = [
    HospitalProfile(),
    FlightsProfile(),
    BeersProfile(),
    RayyanProfile(),
    TaxProfile(),
    AllergenProfile(),
    EudractProfile(),
]


def get_profile_by_name(profile_name: str) -> DatasetProfile:
    for profile in PROFILES:
        if profile.name == profile_name:
            return profile
    raise ValueError(f"Unknown profile: {profile_name}")


def resolve_profile(
    input_csv: str | Path,
    df: pd.DataFrame,
    profile_name: str | None = None,
) -> DatasetProfile:
    path = Path(input_csv)

    if profile_name:
        return get_profile_by_name(profile_name)

    for profile in PROFILES:
        if profile.matches_path(path):
            return profile

    for profile in PROFILES:
        if profile.matches_columns(list(df.columns)):
            return profile

    available = ", ".join(profile.name for profile in PROFILES)
    raise ValueError(
        f"Could not determine dataset profile for '{path.name}'. "
        f"Available profiles: {available}. "
        f"Pass --profile explicitly."
    )