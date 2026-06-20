#!/usr/bin/env python3
"""Generate reproducible telecom CSV datasets."""

from __future__ import annotations

import argparse
from pathlib import Path

from telecom_project.generate_data import generate_daily_usage, generate_user_profiles


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate telecom sample datasets.")
    parser.add_argument("--user-count", type=int, default=200, help="Number of synthetic users.")
    parser.add_argument("--days", type=int, default=30, help="Number of daily records per user.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducible output.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/raw"),
        help="Directory where CSV files will be written.",
    )
    args = parser.parse_args()

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    profiles = generate_user_profiles(user_count=args.user_count, seed=args.seed)
    usage = generate_daily_usage(profiles=profiles, days=args.days, seed=args.seed)

    profile_path = output_dir / "user_profiles.csv"
    usage_path = output_dir / "daily_usage.csv"
    profiles.to_csv(profile_path, index=False)
    usage.to_csv(usage_path, index=False)

    print(f"Generated profiles: {profile_path}")
    print(f"Generated usage   : {usage_path}")
    print(f"Rows -> profiles={len(profiles)}, usage={len(usage)}")


if __name__ == "__main__":
    main()
