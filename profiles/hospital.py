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


class HospitalProfile(DatasetProfile):
    def __init__(self) -> None:
        super().__init__(
            name="hospital",
            filename_patterns=["hospital", "measure", "provider"],
            string_columns=[
                "ZipCode",
                "PhoneNumber",
                "MeasureCode",
                "Stateavg",
                "Score",
                "Sample",
            ],
            numeric_columns=[
                "ProviderNumber",
            ],
            categorical_columns=[
                "City",
                "State",
                "CountyName",
                "HospitalType",
                "HospitalOwner",
                "EmergencyService",
                "Condition",
            ],
            na_token="empty",
            ear_preferred_condition_columns=["State", "Condition", "HospitalType"],
        )

    def build_error_plan(self, df: pd.DataFrame) -> dict[str, list[ErrorTypeSpec]]:
        # ---------- text helpers ----------
        def typo() -> Typo:
            return Typo({"typo_error_period": 10})

        def typo_fast() -> Typo:
            return Typo({"typo_error_period": 5})

        def extraneous() -> Extraneous:
            return Extraneous({"extraneous_value_template": "({value})"})

        def mojibake() -> Mojibake:
            return Mojibake({
                "encoding_sender": "utf_8",
                "encoding_receiver": "euc_jp",
            })

        def missing() -> MissingValue:
            return MissingValue({"missing_value": None})

        def perm_space() -> Permutate:
            return Permutate({"permutation_separator": " "})

        def perm_dash() -> Permutate:
            return Permutate({"permutation_separator": "-"})

        def perm_underscore() -> Permutate:
            return Permutate({"permutation_separator": "_"})

        def cat_swap() -> CategorySwap:
            return CategorySwap({"mislabel_weighing": "frequency"})

        # ---------- deterministic replace helpers ----------
        def replace_zero_with_o() -> Replace:
            return Replace({"replace_what": "0", "replace_with": "O"})

        def replace_one_with_i() -> Replace:
            return Replace({"replace_what": "1", "replace_with": "I"})

        def replace_dash_with_space() -> Replace:
            return Replace({"replace_what": "-", "replace_with": " "})

        def replace_underscore_with_dash() -> Replace:
            return Replace({"replace_what": "_", "replace_with": "-"})

        def replace_hospital_with_hosp() -> Replace:
            return Replace({"replace_what": "hospital", "replace_with": "hosp"})

        def replace_center_with_ctr() -> Replace:
            return Replace({"replace_what": "center", "replace_with": "ctr"})

        def replace_boulevard_with_blvd() -> Replace:
            return Replace({"replace_what": "boulevard", "replace_with": "blvd"})

        def replace_street_with_st() -> Replace:
            return Replace({"replace_what": "street", "replace_with": "st"})

        def replace_percent_with_empty() -> Replace:
            return Replace({"replace_what": "%", "replace_with": ""})

        def replace_patients_with_empty() -> Replace:
            return Replace({"replace_what": " patients", "replace_with": ""})

        def replace_three_with_e() -> Replace:
            return Replace({"replace_what": "3", "replace_with": "E"})

        def replace_two_with_a() -> Replace:
            return Replace({"replace_what": "2", "replace_with": "A"})

        def replace_one_with_capital_i() -> Replace:
            return Replace({"replace_what": "1", "replace_with": "I"})

        def replace_ami_with_am1() -> Replace:
            return Replace({"replace_what": "ami", "replace_with": "am1"})

        def replace_scip_with_sc1p() -> Replace:
            return Replace({"replace_what": "scip", "replace_with": "sc1p"})
        # ---------- numeric helpers ----------
        def provider_outlier() -> Outlier:
            return Outlier({
                "outlier_coefficient": 1.1,
                "outlier_noise_coeff": 0.02,
            })

        def provider_add_delta() -> AddDelta:
            return AddDelta({"add_delta_value": 100})

        def provider_wrong_unit() -> WrongUnit:
            return WrongUnit({"wrong_unit_scaling": lambda x: x * 10})

        def provider_mistype() -> Mistype:
            return Mistype({"mistype_dtype": "float64"})

        def score_outlier() -> Outlier:
            return Outlier({
                "outlier_coefficient": 1.25,
                "outlier_noise_coeff": 0.05,
            })

        def sample_outlier() -> Outlier:
            return Outlier({
                "outlier_coefficient": 1.75,
                "outlier_noise_coeff": 0.15,
            })

        def score_add_delta() -> AddDelta:
            return AddDelta({"add_delta_value": 5.0})

        def sample_add_delta() -> AddDelta:
            return AddDelta({"add_delta_value": 25})

        def score_wrong_unit() -> WrongUnit:
            return WrongUnit({"wrong_unit_scaling": lambda x: x / 100.0})

        def sample_wrong_unit() -> WrongUnit:
            return WrongUnit({"wrong_unit_scaling": lambda x: x * 10})

        def score_mistype() -> Mistype:
            return Mistype({"mistype_dtype": "int64"})

        def sample_mistype() -> Mistype:
            return Mistype({"mistype_dtype": "float64"})

        general_text_types = [
            ErrorTypeSpec("Typo", typo),
            ErrorTypeSpec("Extraneous", extraneous),
            #ErrorTypeSpec("Mojibake", mojibake),
            ErrorTypeSpec("MissingValue", missing),
        ]

        categorical_types = [
            ErrorTypeSpec("CategorySwap", cat_swap),
            ErrorTypeSpec("MissingValue", missing),
            ErrorTypeSpec("Typo", typo),
        ]

        plan: dict[str, list[ErrorTypeSpec]] = {}

        for col in df.columns:
            if col.lower() == "index":
                plan[col] = []

            elif col == "ProviderNumber":
                plan[col] = [
                    ErrorTypeSpec("MissingValue", missing),
                    ErrorTypeSpec("Outlier_provider", provider_outlier),
                    ErrorTypeSpec("AddDelta_provider", provider_add_delta),
                    ErrorTypeSpec("WrongUnit_provider", provider_wrong_unit),
                    ErrorTypeSpec("Mistype_provider", provider_mistype),
                ]

            elif col == "ZipCode":
                plan[col] = [
                    ErrorTypeSpec("Typo_fast", typo_fast),
                    ErrorTypeSpec("Replace_0_O", replace_zero_with_o),
                    ErrorTypeSpec("Replace_3_E", replace_three_with_e),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "PhoneNumber":
                plan[col] = [
                    ErrorTypeSpec("Typo_fast", typo_fast),
                    ErrorTypeSpec("Replace_3_E", replace_three_with_e),
                    ErrorTypeSpec("Replace_2_A", replace_two_with_a),
                    ErrorTypeSpec("Replace_dash_space", replace_dash_with_space),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "HospitalName":
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Extraneous", extraneous),
                    #ErrorTypeSpec("Mojibake", mojibake),
                    ErrorTypeSpec("Replace_hospital_hosp", replace_hospital_with_hosp),
                    ErrorTypeSpec("Replace_center_ctr", replace_center_with_ctr),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col in {"Address1", "Address2", "Address3"}:
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Extraneous", extraneous),
                    ErrorTypeSpec("Replace_boulevard_blvd", replace_boulevard_with_blvd),
                    ErrorTypeSpec("Replace_street_st", replace_street_with_st),
                    ErrorTypeSpec("Replace_1_I", replace_one_with_capital_i),
                    ErrorTypeSpec("Permutate_space", perm_space),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "MeasureName":
                plan[col] = [
                    ErrorTypeSpec("Typo", typo),
                    ErrorTypeSpec("Extraneous", extraneous),
                    #ErrorTypeSpec("Mojibake", mojibake),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "MeasureCode":
                plan[col] = [
                    ErrorTypeSpec("Typo_fast", typo_fast),
                    ErrorTypeSpec("Replace_0_O", replace_ami_with_am1),
                    ErrorTypeSpec("Replace_1_I", replace_scip_with_sc1p),
                    ErrorTypeSpec("Replace_dash_space", replace_dash_with_space),
                    ErrorTypeSpec("Permutate_dash", perm_dash),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "Stateavg":
                plan[col] = [
                    ErrorTypeSpec("Typo_fast", typo_fast),
                    ErrorTypeSpec("Replace_dash_space", replace_dash_with_space),
                    ErrorTypeSpec("Replace_underscore_dash", replace_underscore_with_dash),
                    ErrorTypeSpec("Permutate_underscore", perm_underscore),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "Score":
                plan[col] = [
                    ErrorTypeSpec("Typo_fast", typo_fast),
                    ErrorTypeSpec("Replace_remove_percent", replace_percent_with_empty),
                    ErrorTypeSpec("Extraneous", extraneous),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "Sample":
                plan[col] = [
                    ErrorTypeSpec("Typo_fast", typo_fast),
                    ErrorTypeSpec("Replace_remove_patients", replace_patients_with_empty),
                    ErrorTypeSpec("Permutate_space", perm_space),
                    ErrorTypeSpec("Extraneous", extraneous),
                    ErrorTypeSpec("MissingValue", missing),
                ]

            elif col == "ScoreValue":
                plan[col] = [
                    ErrorTypeSpec("MissingValue", missing),
                    ErrorTypeSpec("Outlier_score", score_outlier),
                    ErrorTypeSpec("AddDelta_score", score_add_delta),
                    ErrorTypeSpec("WrongUnit_score", score_wrong_unit),
                    ErrorTypeSpec("Mistype_score", score_mistype),
                ]

            elif col == "SampleValue":
                plan[col] = [
                    ErrorTypeSpec("MissingValue", missing),
                    ErrorTypeSpec("Outlier_sample", sample_outlier),
                    ErrorTypeSpec("AddDelta_sample", sample_add_delta),
                    ErrorTypeSpec("WrongUnit_sample", sample_wrong_unit),
                    ErrorTypeSpec("Mistype_sample", sample_mistype),
                ]

            elif col in {
                "City",
                "State",
                "CountyName",
                "HospitalType",
                "HospitalOwner",
                "EmergencyService",
                "Condition",
            }:
                plan[col] = categorical_types

            else:
                plan[col] = general_text_types

        return plan