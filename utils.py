from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd


def stable_seed(*parts: object, mod: int = 2**32 - 1) -> int:
    """Deterministic seed from arbitrary parts."""
    s = "|".join(map(str, parts)).encode("utf-8")
    digest = hashlib.blake2b(s, digest_size=8).digest()
    return int.from_bytes(digest, "little") % mod


def safe_name(s: str) -> str:
    """Filesystem-safe token."""
    s = re.sub(r"[^A-Za-z0-9_.-]+", "_", s.strip())
    return s[:180] if len(s) > 180 else s


def ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def maybe_cast_numeric(series: pd.Series, min_success: float = 0.9) -> pd.Series:
    """
    Try to cast to numeric if most non-null values parse.
    Keeps original if not confident.
    """
    non_null = series.dropna()
    if non_null.empty:
        return series

    coerced = pd.to_numeric(series, errors="coerce")
    success = coerced.notna().sum() / max(series.notna().sum(), 1)
    return coerced if success >= min_success else series