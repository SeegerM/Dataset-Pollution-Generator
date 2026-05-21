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
    WrongUnit,
)

from profiles.base import DatasetProfile, ErrorTypeSpec


class TaxProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="tax",
            filename_patterns=["tax", "income_tax", "taxpayer"],
            string_columns=[
                "f_name",
                "l_name",
                "area_code",
                "phone",
                "zip",
            ],
            numeric_columns=[
                "salary",
                "rate",
                "single_exemp",
                "married_exemp",
                "child_exemp",
            ],
            categorical_columns=[
                "gender",
                "city",
                "state",
                "marital_status",
                "has_child",
            ],
            na_token=None,
            ear_preferred_condition_columns=[
                "state",
                "marital_status",
                "has_child",
                "gender",
            ],
            read_csv_kwargs={
                "dtype": {
                    "area_code": "string",
                    "phone": "string",
                    "zip": "string",
                }
            },
        )

    def preprocess(self, df: pd.DataFrame, na_token: str | None = None) -> pd.DataFrame:
        df = super().preprocess(df, na_token=na_token)

        # Preserve identifier formatting
        if "area_code" in df.columns:
            df["area_code"] = df["area_code"].astype("string").str.zfill(3)

        if "zip" in df.columns:
            df["zip"] = df["zip"].astype("string").str.zfill(5)

        if "phone" in df.columns:
            df["phone"] = df["phone"].astype("string")

        return df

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

        def perm_space() -> Permutate:
            return Permutate(config={"permutation_separator": " "})

        def perm_dash() -> Permutate:
            return Permutate(config={"permutation_separator": "-"})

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

        cat_types = [
            ErrorTypeSpec("CategorySwap", cat_swap),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Typo", typo),
        ]

        numeric_types = [
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Outlier", outlier),
            ErrorTypeSpec("AddDelta", add_delta),
            ErrorTypeSpec("WrongUnit", wrong_unit),
            ErrorTypeSpec("Mistype", mistype),
        ]

        plan: dict[str, list[ErrorTypeSpec]] = {}

        for col in df.columns:
            if col in {"f_name", "l_name"}:
                plan[col] = text_types

            elif col == "city":
                plan[col] = text_types + [ErrorTypeSpec("Permutate_space", perm_space)]

            elif col in {"state", "gender", "marital_status", "has_child"}:
                plan[col] = cat_types

            elif col in {"area_code", "zip"}:
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Replace", replace),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "phone":
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Replace", replace),
                    ErrorTypeSpec("Permutate_dash", perm_dash),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col in {
                "salary",
                "rate",
                "single_exemp",
                "married_exemp",
                "child_exemp",
            }:
                plan[col] = numeric_types

            else:
                plan[col] = text_types

        return plan