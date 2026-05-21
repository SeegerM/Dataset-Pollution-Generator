from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import pandas as pd

from utils import maybe_cast_numeric


@dataclass(frozen=True)
class ErrorTypeSpec:
    name: str
    factory: Callable[[], object]


@dataclass
class DatasetProfile:
    name: str
    filename_patterns: list[str] = field(default_factory=list)

    string_columns: list[str] = field(default_factory=list)
    numeric_columns: list[str] = field(default_factory=list)
    categorical_columns: list[str] = field(default_factory=list)

    na_token: str | None = None
    ear_preferred_condition_columns: list[str] = field(default_factory=list)

    read_csv_kwargs: dict = field(default_factory=dict)

    def matches_path(self, path: Path) -> bool:
        stem = path.stem.lower()
        return any(pattern.lower() in stem for pattern in self.filename_patterns)

    def matches_columns(self, columns: list[str]) -> bool:
        expected = set(
            self.string_columns + self.numeric_columns + self.categorical_columns
        )
        if not expected:
            return False
        found = expected.intersection(columns)
        return len(found) >= max(3, len(expected) // 3)

    def preprocess(self, df: pd.DataFrame, na_token: str | None = None) -> pd.DataFrame:
        df = df.copy()

        effective_na_token = na_token if na_token is not None else self.na_token
        if effective_na_token:
            df = df.replace(effective_na_token, pd.NA)

        for col in self.string_columns:
            if col in df.columns:
                df[col] = df[col].astype("string")

        for col in self.numeric_columns:
            if col in df.columns:
                df[col] = maybe_cast_numeric(df[col])

        for col in self.categorical_columns:
            if col in df.columns:
                df[col] = df[col].astype("category")

        return df

    def build_error_plan(self, df: pd.DataFrame) -> dict[str, list[ErrorTypeSpec]]:
        raise NotImplementedError("Each profile must implement build_error_plan().")

    def choose_ear_condition_column(self, df: pd.DataFrame, target_col: str) -> str | None:
        for col in self.ear_preferred_condition_columns:
            if col in df.columns and col != target_col:
                return col

        for col in df.columns:
            if col != target_col:
                return col

        return None