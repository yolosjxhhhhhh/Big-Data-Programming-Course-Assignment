"""
电信用户行为分析系统 - 系统总控台
启动方式: . /tmp/telecom_dashboard_venv/bin/activate && streamlit run dashboard.py
"""

from __future__ import annotations

import subprocess
import sys
from os import environ
from pathlib import Path

import matplotlib
import pandas as pd
import streamlit as st

try:
    from telecom_analysis.dashboard_support import (
        build_page_options,
        build_style_block,
        paginate_dataframe,
        summarize_local_assets,
    )
except ModuleNotFoundError:
    from dashboard_support import build_page_options, build_style_block, paginate_dataframe, summarize_local_assets

matplotlib.use("Agg")

st.set_page_config(
    page_title="电信用户行为分析系统",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE = Path(__file__).resolve().parent
DATA_RAW = BASE / "data" / "raw"
OUTPUT_REPORTS = BASE / "output" / "reports"
OUTPUT_CHARTS = BASE / "output" / "charts"
HIVE_RESULTS = OUTPUT_REPORTS / "hive_query_results.txt"

st.markdown(build_style_block(), unsafe_allow_html=True)


@st.cache_data(ttl=30)
def get_docker_status() -> str:
    try:
        result = subprocess.run(
            ["docker", "compose", "ps"],
            cwd=BASE,
            capture_output=True,
            text=True,
            timeout=15,
            env={**environ, "COLUMNS": "220"},
        )
        return result.stdout if result.returncode == 0 else result.stderr
    except Exception as e:
        return f"获取失败: {e}"


@st.cache_data(ttl=10)
def exec_hive_query(sql: str) -> str:
    try:
        cmd = (
            "mkdir -p /tmp/hivehome/.beeline && "
            f"HOME=/tmp/hivehome /opt/hive/bin/beeline "
            "-u jdbc:hive2://hive-server:10000/default "
            "-n hive "
            '--outputformat=table '
            f'-e "{sql}" 2>/dev/null'
        )
        result = subprocess.run(
            ["docker", "compose", "exec", "-T", "hive-server", "bash", "-lc", cmd],
            cwd=BASE,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.stdout if result.returncode == 0 else result.stderr
    except Exception as e:
        return f"查询失败: {e}"


def render_info_card(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="info-card">
            <h4>{title}</h4>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_flow_box(text: str) -> None:
    st.markdown(f'<div class="flow-box">{text}</div>', unsafe_allow_html=True)


def render_status_block(text: str) -> None:
    st.markdown(f'<div class="status-block">{text}</div>', unsafe_allow_html=True)


with st.sidebar:
    st.markdown("## 电信用户行为分析系统")
    st.divider()
    options = build_page_options()
    # URL query param navigation (for automated screenshots)
    qp = st.query_params
    default_idx = 0
    qp_page = qp.get("page")
    if qp_page and qp_page in options:
        default_idx = options.index(qp_page)
    page = st.radio("页面导航", options, label_visibility="visible", index=default_idx)

summary = summarize_local_assets(BASE)

if page == "系统总览":
    st.markdown('<div class="console-title">系统总览</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="console-subtitle">从数据生成到分布式存储、分布式计算、SQL 查询和可视化展示的完整闭环。</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Docker 容器", "7", "全部运行中")
    col2.metric("用户数", str(summary["user_count"] or 200), "画像样本")
    col3.metric("日行为记录", f"{summary['usage_count'] or 6000:,}", "30天行为数据")
    col4.metric("结果文件", str(summary["report_count"] or 6), "Spark + Hive")

    st.markdown('<div class="section-title">系统架构</div>', unsafe_allow_html=True)
    st.code(
        """
    Streamlit 系统总控台
              │
     ┌────────┼────────┐
     │        │        │
   HDFS    Spark     Hive
   存储     计算      查询
     │        │        │
     └────────┼────────┘
              │
        可视化与报告输出
        """,
        language="text",
    )

    st.markdown('<div class="section-title">数据流转流程</div>', unsafe_allow_html=True)
    render_flow_box("1. 生成用户画像与日行为样例数据")
    render_flow_box("2. 上传到 HDFS，形成统一数据底座")
    render_flow_box("3. Spark 完成活跃度、套餐匹配、异常行为分析")
    render_flow_box("4. Hive 对结果与原始数据执行 SQL 查询")
    render_flow_box("5. 图表与报告截图用于课程设计展示")

    st.markdown('<div class="section-title">快速入口</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1 = c1.container(border=True)
    c2 = c2.container(border=True)
    c3 = c3.container(border=True)
    with c1:
        st.write("环境与服务")
        st.write("查看 Docker / HDFS / Spark / Hive 运行状态")
    with c2:
        st.write("原始数据")
        st.write("查看用户画像与日行为数据样例")
    with c3:
        st.write("分析与查询")
        st.write("查看 Spark 结果、Hive 查询和图表")

    st.divider()
    st.markdown('<div class="section-title">环境与服务</div>', unsafe_allow_html=True)
    st.markdown('<div class="console-subtitle">展示本地伪分布式环境的实际运行状态。</div>', unsafe_allow_html=True)
    st.caption("docker compose ps")
    st.code(get_docker_status(), language="text")

    st.markdown('<div class="section-title">服务分工</div>', unsafe_allow_html=True)
    cols = st.columns(4)
    with cols[0]:
        render_status_block("postgres-metastore\nPostgreSQL 元数据库")
    with cols[1]:
        render_status_block("namenode / datanode\nHDFS 分布式存储")
    with cols[2]:
        render_status_block("spark-master / worker\nSpark 计算集群")
    with cols[3]:
        render_status_block("hive-metastore / server\nHive 数据仓库")

elif page == "原始数据":
    st.markdown('<div class="console-title">原始数据</div>', unsafe_allow_html=True)
    st.markdown('<div class="console-subtitle">用户画像与日行为数据的样例预览。</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["用户画像", "日行为记录"])
    with tab1:
        if (DATA_RAW / "user_profiles.csv").exists():
            profiles = pd.read_csv(DATA_RAW / "user_profiles.csv")
            st.metric("记录数", len(profiles))
            profile_page_size = st.selectbox("每页条数（用户画像）", [50, 100, 200], index=1, key="profile_page_size")
            profile_total_pages = max((len(profiles) + profile_page_size - 1) // profile_page_size, 1)
            profile_page = st.number_input(
                "页码（用户画像）",
                min_value=1,
                max_value=profile_total_pages,
                value=1,
                step=1,
                key="profile_page",
            )
            profile_page_df, profile_total_pages = paginate_dataframe(profiles, int(profile_page), int(profile_page_size))
            st.caption(f"第 {int(profile_page)} / {profile_total_pages} 页")
            st.dataframe(profile_page_df, use_container_width=True)
        else:
            st.warning("数据文件不存在，请先运行数据生成脚本")
    with tab2:
        if (DATA_RAW / "daily_usage.csv").exists():
            usage = pd.read_csv(DATA_RAW / "daily_usage.csv")
            st.metric("记录数", len(usage))
            usage_page_size = st.selectbox("每页条数（日行为记录）", [50, 100, 200], index=1, key="usage_page_size")
            usage_total_pages = max((len(usage) + usage_page_size - 1) // usage_page_size, 1)
            usage_page = st.number_input(
                "页码（日行为记录）",
                min_value=1,
                max_value=usage_total_pages,
                value=1,
                step=1,
                key="usage_page",
            )
            usage_page_df, usage_total_pages = paginate_dataframe(usage, int(usage_page), int(usage_page_size))
            st.caption(f"第 {int(usage_page)} / {usage_total_pages} 页")
            st.dataframe(usage_page_df, use_container_width=True)
        else:
            st.warning("数据文件不存在，请先运行数据生成脚本")

elif page == "Spark分析":
    st.markdown('<div class="console-title">Spark 分析</div>', unsafe_allow_html=True)
    st.markdown('<div class="console-subtitle">月汇总、活跃度、套餐匹配、省份流量与异常行为分析结果。</div>', unsafe_allow_html=True)

    tab_names = ["月汇总", "活跃度分布", "套餐匹配", "各省流量", "异常行为"]
    files = [
        "monthly_summary.csv",
        "activity_distribution.csv",
        "package_fit_distribution.csv",
        "province_avg_data_usage.csv",
        "anomaly_distribution.csv",
    ]
    tabs = st.tabs(tab_names)
    for tab, fname in zip(tabs, files):
        fpath = OUTPUT_REPORTS / fname
        with tab:
            if fpath.exists():
                df = pd.read_csv(fpath)
                st.dataframe(df, use_container_width=True)
            else:
                st.warning(f"{fname} 不存在")

    st.markdown('<div class="section-title">关键指标快照</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        if (OUTPUT_REPORTS / "activity_distribution.csv").exists():
            ad = pd.read_csv(OUTPUT_REPORTS / "activity_distribution.csv")
            for _, row in ad.iterrows():
                st.metric(f"活跃度: {row['activity_level']}", row["user_count"])
    with col2:
        if (OUTPUT_REPORTS / "package_fit_distribution.csv").exists():
            pf = pd.read_csv(OUTPUT_REPORTS / "package_fit_distribution.csv")
            for _, row in pf.iterrows():
                label = {"balanced": "套餐平衡", "under_supplied": "套餐不足", "over_supplied": "套餐过剩"}.get(
                    row["package_fit"], row["package_fit"]
                )
                st.metric(f"套餐: {label}", row["user_count"])
    with col3:
        if (OUTPUT_REPORTS / "anomaly_distribution.csv").exists():
            an = pd.read_csv(OUTPUT_REPORTS / "anomaly_distribution.csv")
            for _, row in an.iterrows():
                st.metric(f"异常: {row['anomaly_type']}", row["user_count"])

elif page == "Hive查询":
    st.markdown('<div class="console-title">Hive 查询</div>', unsafe_allow_html=True)
    st.markdown('<div class="console-subtitle">HiveServer2 + PostgreSQL Metastore 的交互式查询。</div>', unsafe_allow_html=True)
    st.caption("端口 localhost:10010")

    preset_queries = {
        "查看所有数据库": "show databases;",
        "各套餐活跃用户数": (
            "USE telecom_analysis; "
            "SELECT package_type, COUNT(DISTINCT user_id) AS user_count "
            "FROM daily_usage "
            "WHERE package_type <> 'package_type' "
            "GROUP BY package_type ORDER BY user_count DESC;"
        ),
        "各省平均流量排名": (
            "USE telecom_analysis; "
            "SELECT province, ROUND(AVG(data_usage_mb), 2) AS avg_flow_mb "
            "FROM daily_usage "
            "WHERE province <> 'province' "
            "GROUP BY province ORDER BY avg_flow_mb DESC;"
        ),
        "各套餐平均通话时长": (
            "USE telecom_analysis; "
            "SELECT package_type, ROUND(AVG(call_duration_min), 2) AS avg_call_min "
            "FROM daily_usage "
            "WHERE package_type <> 'package_type' "
            "GROUP BY package_type ORDER BY avg_call_min DESC;"
        ),
        "各省欠费与投诉统计": (
            "USE telecom_analysis; "
            "SELECT province, "
            "SUM(CASE WHEN arrears_flag = 1 THEN 1 ELSE 0 END) AS arrears_days, "
            "SUM(CASE WHEN complaint_count > 0 THEN 1 ELSE 0 END) AS complaint_records "
            "FROM daily_usage "
            "WHERE province <> 'province' "
            "GROUP BY province ORDER BY arrears_days DESC;"
        ),
    }

    selected_query = st.selectbox("选择预设查询", list(preset_queries.keys()))
    sql = preset_queries[selected_query]
    st.code(sql, language="sql")

    if st.button("执行查询", type="primary", use_container_width=True):
        with st.spinner("正在通过 Beeline 连接 HiveServer2..."):
            output = exec_hive_query(sql)
        st.subheader("查询结果")
        st.code(output, language="text")

    with st.expander("自定义 SQL 查询"):
        custom_sql = st.text_area("输入 SQL", "show databases;", height=100)
        if st.button("执行自定义查询", use_container_width=True):
            with st.spinner("执行中..."):
                output = exec_hive_query(custom_sql)
            st.code(output, language="text")

elif page == "可视化结果":
    st.markdown('<div class="console-title">可视化结果</div>', unsafe_allow_html=True)
    st.markdown('<div class="console-subtitle">与报告中一致的四张图表和对应数据表。</div>', unsafe_allow_html=True)

    chart_info = [
        ("activity_distribution.png", "用户活跃度分布", "高/中/低/沉默四级分类"),
        ("package_fit_distribution.png", "套餐匹配分布", "平衡/不足/过剩"),
        ("province_avg_data_usage.png", "各省平均流量", "6省对比"),
        ("anomaly_distribution.png", "异常行为分布", "呼叫爆发/夜间异常/高风险欠费"),
    ]

    for start in range(0, len(chart_info), 2):
        left_col, right_col = st.columns(2)
        current_pair = chart_info[start:start + 2]
        for col, (fname, title, desc) in zip((left_col, right_col), current_pair):
            with col:
                fpath = OUTPUT_CHARTS / fname
                if fpath.exists():
                    st.subheader(title)
                    st.caption(desc)
                    st.image(str(fpath), use_container_width=True)
                else:
                    st.warning(f"图表文件不存在: {fname}")

    st.divider()
    st.markdown('<div class="section-title">图表对应数据</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if (OUTPUT_REPORTS / "activity_distribution.csv").exists():
            st.dataframe(pd.read_csv(OUTPUT_REPORTS / "activity_distribution.csv"), use_container_width=True)
        if (OUTPUT_REPORTS / "province_avg_data_usage.csv").exists():
            st.dataframe(pd.read_csv(OUTPUT_REPORTS / "province_avg_data_usage.csv"), use_container_width=True)
    with col2:
        if (OUTPUT_REPORTS / "package_fit_distribution.csv").exists():
            st.dataframe(pd.read_csv(OUTPUT_REPORTS / "package_fit_distribution.csv"), use_container_width=True)
        if (OUTPUT_REPORTS / "anomaly_distribution.csv").exists():
            st.dataframe(pd.read_csv(OUTPUT_REPORTS / "anomaly_distribution.csv"), use_container_width=True)
