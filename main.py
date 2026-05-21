from __future__ import annotations

import argparse

from core import run_generation


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate corrupted dataset variants based on a dataset profile."
    )

    parser.add_argument(
        "--input-csv",
        required=True,
        help="Path to the input CSV file.",
    )
    parser.add_argument(
        "--out-dir",
        required=True,
        help="Directory where output files will be written.",
    )
    parser.add_argument(
        "--rates",
        nargs="+",
        type=float,
        default=[0.01, 0.05, 0.1],
        help="List of error rates, e.g. --rates 0.01 0.02 0.03",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=1337,
        help="Base random seed.",
    )
    parser.add_argument(
        "--mechanisms",
        nargs="+",
        default=["ECAR", "EAR", "ENAR"],
        choices=["ECAR", "EAR", "ENAR"],
        help="Error mechanisms to apply.",
    )
    parser.add_argument(
        "--na-token",
        default=None,
        help="String token in the CSV that should be treated as missing, e.g. 'empty'.",
    )
    parser.add_argument(
        "--profile",
        default=None,
        help="Optional explicit profile name, e.g. hospital.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    manifest = run_generation(
        input_csv=args.input_csv,
        out_dir=args.out_dir,
        rates=args.rates,
        seed=args.seed,
        mechanisms=args.mechanisms,
        na_token=args.na_token,
        profile_name=args.profile,
    )

    print("Generation finished.")
    print(f"Created manifest with {len(manifest)} rows.")

#if __name__ == "__main__":
#   main()

if __name__ == "__main__":
    manifest = run_generation(
        input_csv="../data/hospital/clean/clean.csv",
        out_dir="../data/hospital/polluted/output",
        rates=[0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.05, 0.015, 0.025, 0.035, 0.045],
        seed=7,
        mechanisms=["ECAR", "ENAR", "EAR"],
        na_token="empty",
        profile_name="hospital",
    )