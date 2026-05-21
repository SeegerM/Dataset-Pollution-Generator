from __future__ import annotations

import random
import warnings
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd

from tab_err import ErrorModel
from tab_err.error_mechanism import EAR, ECAR, ENAR

from profiles import DatasetProfile
from utils import ensure_dir, safe_name, stable_seed


def generate_variants(
    df: pd.DataFrame,
    profile: DatasetProfile,
    out_dir: Path,
    error_rates: list[float],
    base_seed: int,
    include_mechanisms: Iterable[str] = ("ECAR", "EAR", "ENAR"),
    na_token: str | None = None,
) -> pd.DataFrame:
    ensure_dir(out_dir)

    df = profile.preprocess(df, na_token=na_token)

    mechanisms: dict[str, Callable[[str], object]] = {}

    if "ECAR" in include_mechanisms:
        mechanisms["ECAR"] = lambda col: ECAR(seed=None)

    if "ENAR" in include_mechanisms:
        mechanisms["ENAR"] = lambda col: ENAR(seed=None)

    if "EAR" in include_mechanisms:
        mechanisms["EAR"] = lambda col: EAR(
            condition_to_column=profile.choose_ear_condition_column(df, col),
            seed=None,
        )

    plan = profile.build_error_plan(df)
    manifest_rows: list[dict[str, object]] = []

    for col, specs in plan.items():
        if not specs:
            continue

        for mech_name, mech_factory in mechanisms.items():
            for spec in specs:
                for rate in error_rates:
                    variant_seed = stable_seed(
                        base_seed, profile.name, col, mech_name, spec.name, rate
                    )

                    random.seed(variant_seed)

                    mech = mech_factory(col)
                    if hasattr(mech, "_seed"):
                        mech._seed = variant_seed  # noqa: SLF001

                    err_type = spec.factory()
                    if hasattr(err_type, "_seed"):
                        err_type._seed = variant_seed + 1  # noqa: SLF001

                    model = ErrorModel(
                        error_mechanism=mech,
                        error_type=err_type,
                        error_rate=rate,
                    )

                    try:
                        with warnings.catch_warnings():
                            warnings.simplefilter("ignore")
                            df_err, mask = model.apply(df, col)
                    except Exception as e:
                        manifest_rows.append(
                            {
                                "profile": profile.name,
                                "column": col,
                                "mechanism": mech_name,
                                "error_type": spec.name,
                                "target_error_rate": rate,
                                "status": "skipped",
                                "reason": repr(e),
                            }
                        )
                        continue

                    actual_rate = float(mask[col].mean()) if col in mask.columns else None
                    stem = safe_name(
                        f"{profile.name}__{col}__{mech_name}__{spec.name}__r{rate:g}"
                    )

                    df_path = out_dir / f"{stem}.csv"
                    mask_path = out_dir / f"{stem}__mask.csv"

                    df_err.to_csv(df_path, index=False)
                    mask.to_csv(mask_path, index=False)

                    manifest_rows.append(
                        {
                            "profile": profile.name,
                            "column": col,
                            "mechanism": mech_name,
                            "error_type": spec.name,
                            "target_error_rate": rate,
                            "actual_error_rate": actual_rate,
                            "dataset_path": str(df_path),
                            "mask_path": str(mask_path),
                            "status": "ok",
                            "seed": variant_seed,
                        }
                    )

    manifest = pd.DataFrame(manifest_rows)
    manifest.to_csv(out_dir / "manifest.csv", index=False)
    return manifest


def run_generation(
    input_csv: str | Path,
    out_dir: str | Path,
    rates: list[float] | None = None,
    seed: int = 1337,
    mechanisms: list[str] | None = None,
    na_token: str | None = None,
    profile_name: str | None = None,
) -> pd.DataFrame:
    from registry import resolve_profile

    input_csv = Path(input_csv)
    out_dir = Path(out_dir)

    if rates is None:
        rates = [0.01, 0.05, 0.1]

    if mechanisms is None:
        mechanisms = ["ECAR", "EAR", "ENAR"]

    df = pd.read_csv(input_csv).convert_dtypes()
    profile = resolve_profile(input_csv=input_csv, df=df, profile_name=profile_name)

    return generate_variants(
        df=df,
        profile=profile,
        out_dir=out_dir,
        error_rates=rates,
        base_seed=seed,
        include_mechanisms=mechanisms,
        na_token=na_token,
    )