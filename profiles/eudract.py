from __future__ import annotations

import pandas as pd

from tab_err.error_type import (
    CategorySwap,
    MissingValue,
    Permutate,
    Replace,
    Typo,
)

from profiles.base import DatasetProfile, ErrorTypeSpec


EUDRACT_CATEGORICAL_COLUMNS = [
    "randomised",
    "crossover",
    "parallel_group",
    "open",
    "single_blind",
    "double_blind",
    "controlled",
    "arms",
    "active_comparator",
    "placebo",
]


class EudractProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="eudract",
            filename_patterns=["eudract", "clinical_trial", "clinical_trials"],
            string_columns=[
                "eudract_number",
            ],
            numeric_columns=[],
            categorical_columns=list(EUDRACT_CATEGORICAL_COLUMNS),
            na_token=None,
            ear_preferred_condition_columns=[
                "randomised",
                "parallel_group",
                "controlled",
            ],
        )

    def build_error_plan(self, df: pd.DataFrame) -> dict[str, list[ErrorTypeSpec]]:
        def typo() -> Typo:
            return Typo(config={"typo_error_period": 10})

        def replace() -> Replace:
            return Replace(config={"replace_with": ""})

        def missing() -> MissingValue:
            return MissingValue(config={"missing_value": None})

        def cat_swap() -> CategorySwap:
            return CategorySwap(config={"mislabel_weighing": "frequency"})

        def perm_dash() -> Permutate:
            return Permutate(config={"permutation_separator": "-"})

        identifier_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Replace", replace),
            ErrorTypeSpec("MissingValue", missing),
        ]

        category_types = [
            ErrorTypeSpec("CategorySwap", cat_swap),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Typo", typo),
        ]

        categorical_set = set(EUDRACT_CATEGORICAL_COLUMNS)

        plan: dict[str, list[ErrorTypeSpec]] = {}

        for col in df.columns:
            if col.lower() == "index":
                plan[col] = []

            elif col == "eudract_number":
                plan[col] = identifier_types + [
                    ErrorTypeSpec("Permutate_dash", perm_dash),
                ]

            elif col in categorical_set:
                plan[col] = category_types

            else:
                plan[col] = category_types

        return plan
