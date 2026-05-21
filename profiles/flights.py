from __future__ import annotations

import pandas as pd

from tab_err.error_type import (
    CategorySwap,
    Extraneous,
    MissingValue,
    Mojibake,
    Replace,
    Typo,
)

from profiles.base import DatasetProfile, ErrorTypeSpec


class FlightsProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="flights",
            filename_patterns=["flight", "flights", "airline"],
            string_columns=[
                "flight",
                "sched_dep_time",
                "act_dep_time",
                "sched_arr_time",
                "act_arr_time",
            ],
            numeric_columns=[],
            categorical_columns=["src"],
            na_token=None,
            ear_preferred_condition_columns=["src", "flight"],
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

        plan: dict[str, list[ErrorTypeSpec]] = {}

        text_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Extraneous", extraneous),
            ErrorTypeSpec("Mojibake", mojibake),
            ErrorTypeSpec("Replace", replace),
            ErrorTypeSpec("MissingValue", missing),
        ]

        time_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Replace", replace),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Extraneous", extraneous),
        ]

        categorical_types = [
            ErrorTypeSpec("CategorySwap", cat_swap),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Typo", typo),
        ]

        for col in df.columns:
            if col.lower() in {"tuple_id", "id", "index"}:
                plan[col] = []

            elif col == "src":
                plan[col] = categorical_types

            elif col == "flight":
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Replace", replace),
                    ErrorTypeSpec("MissingValue", missing),
                    ErrorTypeSpec("Extraneous", extraneous),
                ]

            elif col in {
                "sched_dep_time",
                "act_dep_time",
                "sched_arr_time",
                "act_arr_time",
            }:
                plan[col] = time_types

            else:
                plan[col] = text_types

        return plan