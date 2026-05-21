from __future__ import annotations

import pandas as pd

from tab_err.error_type import (
    AddDelta,
    CategorySwap,
    Extraneous,
    MissingValue,
    Mistype,
    Mojibake,
    Outlier,
    Replace,
    Typo,
    WrongUnit,
)

from profiles.base import DatasetProfile, ErrorTypeSpec


class BeersProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="beers",
            filename_patterns=["beer", "beers", "brewery"],
            string_columns=[
                "id",
                "brewery_id",
            ],
            numeric_columns=[
                "ounces",
                "abv",
                "ibu",
            ],
            categorical_columns=[
                "style",
                "city",
                "state",
            ],
            na_token=None,
            ear_preferred_condition_columns=["style", "state", "city"],
        )

    def build_error_plan(self, df: pd.DataFrame) -> dict[str, list[ErrorTypeSpec]]:
        def typo() -> Typo:
            return Typo(config={"typo_error_period": 10})

        def extraneous() -> Extraneous:
            return Extraneous(config={"extraneous_value_template": "({value})"})

        def mojibake() -> Mojibake:
            return Mojibake()

        def replace() -> Replace:
            return Replace(config={"replace_with": ""})

        def missing() -> MissingValue:
            return MissingValue(config={"missing_value": None})

        def cat_swap() -> CategorySwap:
            return CategorySwap(config={"mislabel_weighing": "frequency"})

        def outlier() -> Outlier:
            return Outlier(config={"outlier_coefficient": 1.0, "outlier_noise_coeff": 0.1})

        def add_delta() -> AddDelta:
            return AddDelta(config={"add_delta_value": None})

        def wrong_unit() -> WrongUnit:
            return WrongUnit(config={"wrong_unit_scaling": None})

        def mistype() -> Mistype:
            return Mistype()

        text_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Extraneous", extraneous),
            ErrorTypeSpec("Mojibake", mojibake),
            ErrorTypeSpec("Replace", replace),
            ErrorTypeSpec("MissingValue", missing),
        ]

        category_types = [
            ErrorTypeSpec("CategorySwap", cat_swap),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Typo", typo),
        ]

        numeric_types = [
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Outlier", outlier),
            ErrorTypeSpec("AddDelta", add_delta),
            ErrorTypeSpec("Mistype", mistype),
        ]

        plan: dict[str, list[ErrorTypeSpec]] = {}

        for col in df.columns:
            if col.lower() == "index":
                plan[col] = []

            elif col in {"id", "brewery_id"}:
                # identifier-like columns: keep as string, inject character-level issues
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Replace", replace),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col in {"beer-name", "brewery-name"}:
                plan[col] = text_types

            elif col in {"style", "city", "state"}:
                plan[col] = category_types

            elif col in {"abv", "ibu"}:
                plan[col] = numeric_types

            elif col in {"ounces"}:
                # WrongUnit can make sense here more than for abv/ibu
                plan[col] = numeric_types + [
                    ErrorTypeSpec("WrongUnit", wrong_unit),
                ]

            else:
                # fallback: treat unknown columns as text
                plan[col] = text_types

        return plan