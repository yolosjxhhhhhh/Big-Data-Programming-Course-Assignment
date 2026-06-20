from __future__ import annotations

from pathlib import Path

import pandas as pd


def build_page_options() -> list[str]:
    return [
        "系统总览",
        "原始数据",
        "Spark分析",
        "Hive查询",
        "可视化结果",
    ]


def build_style_block() -> str:
    return """
    <style>
    .stApp {
        background: #f5f7fb;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #17324d 0%, #1d4466 100%);
    }
    [data-testid="stSidebar"] * {
        color: #f3f7fb !important;
    }
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label p {
        font-size: 22px !important;
        font-weight: 700 !important;
    }
    .console-title {
        font-size: 34px;
        font-weight: 700;
        color: #17324d;
        margin-bottom: 0.2rem;
    }
    .console-subtitle {
        font-size: 15px;
        color: #4d6175;
        margin-bottom: 1rem;
    }
    .section-title {
        font-size: 23px;
        font-weight: 700;
        color: #17324d;
        margin-top: 0.8rem;
        margin-bottom: 0.4rem;
    }
    .info-card {
        background: #ffffff;
        border: 1px solid #dbe5f0;
        border-left: 5px solid #2b5c88;
        border-radius: 12px;
        padding: 16px 18px;
        min-height: 118px;
        box-shadow: 0 6px 18px rgba(23, 50, 77, 0.06);
    }
    .info-card h4 {
        margin: 0 0 8px 0;
        color: #17324d;
        font-size: 18px;
    }
    .info-card p {
        margin: 0;
        color: #516579;
        line-height: 1.7;
        font-size: 14px;
    }
    .flow-box {
        background: #ffffff;
        border: 1px solid #d8e2ee;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #29455f;
        font-size: 15px;
    }
    .status-block {
        background: #ffffff;
        border: 1px solid #d8e2ee;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 8px;
    }
    .stCodeBlock, div[data-testid="stCode"] {
        border-radius: 12px;
    }
    </style>
    """


def _count_csv_rows(path: Path) -> int:
    if not path.exists():
        return 0
    return max(len(pd.read_csv(path)), 0)


def summarize_local_assets(base: Path) -> dict[str, int]:
    data_raw = base / "data" / "raw"
    output_reports = base / "output" / "reports"
    output_charts = base / "output" / "charts"
    return {
        "user_count": _count_csv_rows(data_raw / "user_profiles.csv"),
        "usage_count": _count_csv_rows(data_raw / "daily_usage.csv"),
        "report_count": len(list(output_reports.glob("*.csv"))),
        "chart_count": len(list(output_charts.glob("*.png"))),
    }


def paginate_dataframe(df: pd.DataFrame, page: int, page_size: int) -> tuple[pd.DataFrame, int]:
    if page_size <= 0:
        page_size = 100
    total_pages = max((len(df) + page_size - 1) // page_size, 1)
    page = min(max(page, 1), total_pages)
    start = (page - 1) * page_size
    end = start + page_size
    return df.iloc[start:end].copy(), total_pages
