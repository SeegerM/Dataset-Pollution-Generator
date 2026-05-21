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
    Permutate,
    Replace,
    Typo,
)

from profiles.base import DatasetProfile, ErrorTypeSpec


class RayyanProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="rayyan",
            filename_patterns=["rayyan"],
            string_columns=[
                "id",
                "article_title",
                "journal_title",
                "jounral_abbreviation",
                "journal_issn",
                "article_jcreated_at",
                "article_pagination",
                "author_list",
            ],
            numeric_columns=[
                "article_jvolumn",
                "article_jissue",
            ],
            categorical_columns=[
                "article_language",
            ],
            na_token=None,
            ear_preferred_condition_columns=[
                "article_language",
                "journal_title",
                "jounral_abbreviation",
            ],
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

        def perm_dash() -> Permutate:
            return Permutate(config={"permutation_separator": "-"})

        def perm_slash() -> Permutate:
            return Permutate(config={"permutation_separator": "/"})

        def cat_swap() -> CategorySwap:
            return CategorySwap(config={"mislabel_weighing": "frequency"})

        def outlier() -> Outlier:
            return Outlier(config={"outlier_coefficient": 1.0, "outlier_noise_coeff": 0.1})

        def add_delta() -> AddDelta:
            return AddDelta(config={"add_delta_value": None})

        def mistype() -> Mistype:
            return Mistype()

        text_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Extraneous", extraneous),
            ErrorTypeSpec("Mojibake", mojibake),
            ErrorTypeSpec("Replace", replace),
            ErrorTypeSpec("MissingValue", missing),
        ]

        identifier_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Replace", replace),
            ErrorTypeSpec("MissingValue", missing),
        ]

        categorical_types = [
            ErrorTypeSpec("CategorySwap", cat_swap),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Typo", typo),
        ]

        numeric_types = [
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("AddDelta", add_delta),
            ErrorTypeSpec("Mistype", mistype),
            ErrorTypeSpec("Outlier", outlier),
        ]

        plan: dict[str, list[ErrorTypeSpec]] = {}

        for col in df.columns:
            if col.lower() == "index":
                plan[col] = []

            elif col == "id":
                # If you want to keep primary keys untouched, change this to []
                plan[col] = identifier_types

            elif col in {"article_title", "journal_title", "jounral_abbreviation", "author_list"}:
                plan[col] = text_types

            elif col == "journal_issn":
                plan[col] = identifier_types + [
                    ErrorTypeSpec("Permutate_dash", perm_dash),
                ]

            elif col == "article_language":
                plan[col] = categorical_types

            elif col in {"article_jvolumn", "article_jissue"}:
                plan[col] = numeric_types

            elif col == "article_jcreated_at":
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Replace", replace),
                    ErrorTypeSpec("Permutate_slash", perm_slash),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "article_pagination":
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Replace", replace),
                    ErrorTypeSpec("Permutate_dash", perm_dash),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            else:
                plan[col] = text_types

        return plan