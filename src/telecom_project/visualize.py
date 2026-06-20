"""Render report-ready charts from CSV summaries."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt
import pandas as pd

LABEL_TRANSLATIONS = {
    "北京": "Beijing",
    "上海": "Shanghai",
    "广东": "Guangdong",
    "浙江": "Zhejiang",
    "四川": "Sichuan",
    "湖北": "Hubei",
    "广州": "Guangzhou",
    "深圳": "Shenzhen",
    "东莞": "Dongguan",
    "杭州": "Hangzhou",
    "宁波": "Ningbo",
    "温州": "Wenzhou",
    "成都": "Chengdu",
    "绵阳": "Mianyang",
    "武汉": "Wuhan",
    "宜昌": "Yichang",
}


def _normalize_labels(series: pd.Series) -> pd.Series:
    return series.astype(str).map(lambda value: LABEL_TRANSLATIONS.get(value, value))


def _bar_chart(df: pd.DataFrame, label_col: str, value_col: str, title: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(_normalize_labels(df[label_col]), df[value_col], color="#3b82f6")
    ax.set_title(title)
    ax.set_xlabel(label_col)
    ax.set_ylabel(value_col)
    ax.tick_params(axis='x', rotation=20)
    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def render_summary_charts(summary_dir: Path, chart_dir: Path) -> list[Path]:
    summary_dir = Path(summary_dir)
    chart_dir = Path(chart_dir)
    files = []

    activity_df = pd.read_csv(summary_dir / 'activity_distribution.csv')
    files.append(
        _bar_chart(
            activity_df,
            "activity_level",
            "user_count",
            "Activity Level Distribution",
            chart_dir / "activity_distribution.png",
        )
    )

    package_df = pd.read_csv(summary_dir / "package_fit_distribution.csv")
    files.append(
        _bar_chart(
            package_df,
            "package_fit",
            "user_count",
            "Package Fit Distribution",
            chart_dir / "package_fit_distribution.png",
        )
    )

    province_df = pd.read_csv(summary_dir / "province_avg_data_usage.csv")
    files.append(
        _bar_chart(
            province_df,
            "province",
            "avg_data_usage_mb",
            "Average Data Usage by Province",
            chart_dir / "province_avg_data_usage.png",
        )
    )

    anomaly_df = pd.read_csv(summary_dir / "anomaly_distribution.csv")
    files.append(
        _bar_chart(
            anomaly_df,
            "anomaly_type",
            "user_count",
            "Anomaly Type Distribution",
            chart_dir / "anomaly_distribution.png",
        )
    )
    return files
