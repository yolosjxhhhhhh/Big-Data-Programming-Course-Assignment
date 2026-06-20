#!/usr/bin/env python3
"""Render chart PNGs from generated summary CSV files."""

from __future__ import annotations

import argparse
from pathlib import Path

from telecom_project.visualize import render_summary_charts


def main() -> None:
    parser = argparse.ArgumentParser(description="Render telecom analysis charts.")
    parser.add_argument("--summary-dir", type=Path, default=Path("output/reports"))
    parser.add_argument("--chart-dir", type=Path, default=Path("output/charts"))
    args = parser.parse_args()

    created = render_summary_charts(summary_dir=args.summary_dir, chart_dir=args.chart_dir)
    print("Created chart files:")
    for path in created:
        print(f"- {path}")


if __name__ == "__main__":
    main()
