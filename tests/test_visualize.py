from pathlib import Path

import pandas as pd

from telecom_project.visualize import render_summary_charts


def test_render_summary_charts_creates_png_files(output_dir: Path):
    summary_dir = output_dir / "reports"
    chart_dir = output_dir / "charts"
    summary_dir.mkdir(parents=True, exist_ok=True)

    pd.DataFrame(
        {
            "activity_level": ["high", "medium", "low"],
            "user_count": [12, 23, 6],
        }
    ).to_csv(summary_dir / "activity_distribution.csv", index=False)

    pd.DataFrame(
        {
            "package_fit": ["balanced", "under_supplied", "over_supplied"],
            "user_count": [19, 8, 5],
        }
    ).to_csv(summary_dir / "package_fit_distribution.csv", index=False)

    pd.DataFrame(
        {
            "province": ["北京", "上海"],
            "avg_data_usage_mb": [2345.2, 1988.4],
        }
    ).to_csv(summary_dir / "province_avg_data_usage.csv", index=False)

    pd.DataFrame(
        {
            "anomaly_type": ["abnormal_night_usage", "suspicious_call_burst"],
            "user_count": [7, 3],
        }
    ).to_csv(summary_dir / "anomaly_distribution.csv", index=False)

    created = render_summary_charts(summary_dir=summary_dir, chart_dir=chart_dir)

    assert len(created) == 4
    assert all(path.suffix == ".png" for path in created)
    assert all(path.exists() for path in created)
