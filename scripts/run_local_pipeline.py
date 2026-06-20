#!/usr/bin/env python3
"""Run the Spark pipeline against local files or HDFS paths."""

from __future__ import annotations

import argparse
from pathlib import Path

from pyspark.sql import SparkSession

from telecom_project.spark_pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run telecom Spark analysis pipeline.")
    parser.add_argument("--profile-path", required=True, help="CSV path for user profiles.")
    parser.add_argument("--usage-path", required=True, help="CSV path for daily usage.")
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory where report CSV files are written.",
    )
    parser.add_argument(
        "--master",
        default="local[2]",
        help="Spark master URL, e.g. local[2] or spark://spark-master:7077.",
    )
    args = parser.parse_args()

    spark = (
        SparkSession.builder.appName("telecom-analysis-pipeline")
        .master(args.master)
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )
    try:
        outputs = run_pipeline(
            spark=spark,
            profile_path=args.profile_path,
            usage_path=args.usage_path,
            output_dir=args.output_dir,
        )
    finally:
        spark.stop()

    print("Pipeline finished. Generated files:")
    for name, path in outputs.items():
        print(f"- {name}: {Path(path)}")


if __name__ == "__main__":
    main()
