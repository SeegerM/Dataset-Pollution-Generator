from __future__ import annotations

import pandas as pd

from tab_err.error_type import (
    CategorySwap,
    MissingValue,
    Replace,
    Typo,
)

from profiles.base import DatasetProfile, ErrorTypeSpec


ALLERGEN_FLAG_COLUMNS = {
    "nuts",
    "almondnuts",
    "brazil_nuts",
    "macadamia_nuts",
    "hazelnut",
    "pistachio",
    "walnut",
    "cashew",
    "celery",
    "crustaceans",
    "eggs",
    "fish",
    "gluten",
    "lupin",
    "milk",
    "molluscs",
    "mustard",
    "peanut",
    "sesame",
    "soy",
    "sulfite",
}


class AllergenProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="allergen",
            filename_patterns=["allergen", "allergens", "allergy"],
            string_columns=[
                "code",
            ],
            numeric_columns=[],
            categorical_columns=sorted(ALLERGEN_FLAG_COLUMNS),
            na_token=None,
            ear_preferred_condition_columns=["nuts", "milk", "gluten"],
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

        plan: dict[str, list[ErrorTypeSpec]] = {}

        for col in df.columns:
            if col.lower() == "index":
                plan[col] = []

            elif col == "code":
                plan[col] = identifier_types

            elif col in ALLERGEN_FLAG_COLUMNS:
                plan[col] = category_types

            else:
                plan[col] = category_types

        return plan
