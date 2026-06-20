"""
电信用户行为分析 —— Spark 分析 Pipeline

本模块是系统的核心计算引擎，负责：
1. 从 HDFS 读取原始 CSV 数据
2. 按月聚合生成用户月度画像
3. 调用业务规则函数进行标签计算
4. 输出四张分析报表及一份月汇总快照

数据流向：
  HDFS:/telecom/raw/*.csv → Spark DataFrame → groupBy+agg 聚合
  → UDF 标签计算 → collect() → 写入 output/reports/*.csv
"""

from __future__ import annotations

import csv
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql import types as T

from telecom_project.rules import (
    classify_activity_level,
    detect_anomaly_tags,
    evaluate_package_fit,
)

# ── 将 Python 函数注册为 Spark UDF ──────────────────────
# UDF（User Defined Function）允许在 Spark 分布式计算中调用 Python 函数
# Spark 自动将 UDF 和闭包变量序列化后分发到各 Worker 节点并行执行
# StringType() 表示返回值为单值字符串
# ArrayType(StringType()) 表示返回值为字符串数组（一个用户可能有多个异常标签）
_activity_udf = F.udf(classify_activity_level, T.StringType())
_package_fit_udf = F.udf(evaluate_package_fit, T.StringType())
_anomaly_udf = F.udf(detect_anomaly_tags, T.ArrayType(T.StringType()))


def build_monthly_user_summary(usage_df: DataFrame) -> DataFrame:
    """
    将日行为数据聚合为"用户—月份"粒度的月度画像。

    聚合维度：
    - groupBy: user_id, month, province, package_type, plan_price
    - 聚合函数: sum（求和类指标）, countDistinct（登录天数）

    新增计算列：
    - total_events = login_count + call_count + sms_count（通信事件总量）
    - activity_level = classify_activity_level() 的 UDF 调用结果
    - package_fit = evaluate_package_fit() 的 UDF 调用结果
    - anomaly_tags = detect_anomaly_tags() 的 UDF 调用结果（数组类型）

    参数:
        usage_df: 从 CSV 读入的日行为原始 DataFrame
    返回:
        聚合后的月度用户画像 DataFrame
    """
    # 第一步：添加 month 列（从 event_date 中提取 yyyy-MM）
    month_df = usage_df.withColumn(
        'month',
        F.date_format(F.to_date(F.col('event_date')), 'yyyy-MM'),
    )

    # 第二步：按用户-月份分组，计算各维度月总值
    summary = (
        month_df.groupBy('user_id', 'month', 'province', 'package_type', 'plan_price')
        .agg(
            # --- 通信行为汇总 ---
            F.sum('login_count').alias('total_login_count'),          # 月登录总次数
            F.sum('call_count').alias('total_call_count'),            # 月通话总次数
            F.sum('call_duration_min').alias('total_call_duration_min'),  # 月通话总时长
            F.sum('sms_count').alias('total_sms_count'),              # 月短信总条数
            # --- 流量行为汇总 ---
            F.sum('data_usage_mb').alias('total_data_usage_mb'),      # 月总流量
            F.sum('night_data_mb').alias('total_night_data_mb'),      # 月夜间流量
            F.sum('video_data_mb').alias('total_video_data_mb'),      # 月视频流量
            F.sum('music_data_mb').alias('total_music_data_mb'),      # 月音乐流量
            # --- 消费与风险行为汇总 ---
            F.sum('recharge_amount').alias('total_recharge_amount'),  # 月总充值金额
            F.sum('complaint_count').alias('total_complaint_count'),  # 月投诉总次数
            F.sum('arrears_flag').alias('arrears_days'),              # 月欠费天数
            # --- 活跃度相关 ---
            F.countDistinct('event_date').alias('login_days'),        # 月登录天数
        )
        # 第三步：计算通信事件总量（活跃度判定的输入之一）
        .withColumn(
            'total_events',
            F.col('total_login_count') + F.col('total_call_count') + F.col('total_sms_count'),
        )
        # 第四步：调用业务规则 UDF 进行标签计算
        .withColumn(
            'activity_level',
            _activity_udf('total_events', 'total_data_usage_mb', 'login_days'),
        )
        .withColumn(
            'package_fit',
            _package_fit_udf('plan_price', 'total_data_usage_mb', 'total_call_duration_min'),
        )
        .withColumn(
            'anomaly_tags',
            _anomaly_udf(
                # call_count 取月均值（/3 折算为大致月均），其余参数直接使用月总值
                (F.col('total_call_count') / F.lit(3.0)),
                'total_data_usage_mb',
                'total_night_data_mb',
                'total_complaint_count',
                'arrears_days',
            ),
        )
    )
    return summary


def build_report_tables(summary_df: DataFrame) -> dict[str, DataFrame]:
    """
    从月度画像中提取四张分析报表。

    报表说明：
    1. activity_distribution      — 按活跃度等级统计用户数量
    2. package_fit_distribution   — 按套餐匹配状态统计用户数量
    3. province_avg_data_usage    — 各省份平均月流量排名
    4. anomaly_distribution       — 各异常类型涉及的用户数量
       （注意：anomaly_tags 是数组，需要用 explode 展开后再分组）

    参数:
        summary_df: build_monthly_user_summary() 的输出
    返回:
        四张报表的字典，key为报表名称，value为对应的 DataFrame
    """
    # 报表1：活跃度分布
    activity_distribution = (
        summary_df.groupBy('activity_level')
        .agg(F.countDistinct('user_id').alias('user_count'))
        .orderBy(F.desc('user_count'))
    )

    # 报表2：套餐匹配分布
    package_fit_distribution = (
        summary_df.groupBy('package_fit')
        .agg(F.countDistinct('user_id').alias('user_count'))
        .orderBy(F.desc('user_count'))
    )

    # 报表3：各省平均流量
    province_avg_data_usage = (
        summary_df.groupBy('province')
        .agg(F.round(F.avg('total_data_usage_mb'), 2).alias('avg_data_usage_mb'))
        .orderBy(F.desc('avg_data_usage_mb'))
    )

    # 报表4：异常行为分布
    # explode() 将数组列展开为多行，每个标签一行
    # 空数组用 lit('normal') 填充，确保无异常的用户也有统计
    anomaly_distribution = (
        summary_df.withColumn(
            'anomaly_type',
            F.explode(
                F.when(F.size('anomaly_tags') == 0, F.array(F.lit('normal')))
                .otherwise(F.col('anomaly_tags'))
            ),
        )
        .groupBy('anomaly_type')
        .agg(F.countDistinct('user_id').alias('user_count'))
        .orderBy(F.desc('user_count'))
    )

    return {
        'activity_distribution': activity_distribution,
        'package_fit_distribution': package_fit_distribution,
        'province_avg_data_usage': province_avg_data_usage,
        'anomaly_distribution': anomaly_distribution,
    }


def write_dataframe_as_single_csv(df: DataFrame, output_file: Path) -> Path:
    """
    将 Spark DataFrame 写为单个 CSV 文件。

    为什么不用 df.write.csv()？
    → Spark 的 write.csv() 会为每个 Partition 写一个 part-xxxxx 文件，
       对于小规模结果数据，这会产生大量碎片文件。
       本函数通过 collect() 收集到 Driver 端后用 Python csv 模块一次性写入，
       保证输出目录整洁且文件可直接用 Excel/pandas 打开。

    参数:
        df: 待写入的 DataFrame
        output_file: 输出文件路径（Path 对象）
    返回:
        写入的文件路径
    """
    output_file.parent.mkdir(parents=True, exist_ok=True)
    # collect() 将所有分区数据汇聚到 Driver —— 仅适合结果数据量较小的场景
    rows = df.collect()
    field_names = list(df.columns)
    with output_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(field_names)  # 写表头
        for row in rows:
            writer.writerow([row[column] for column in field_names])
    return output_file


def run_pipeline(
    spark: SparkSession,
    profile_path: str,
    usage_path: str,
    output_dir: str,
) -> dict[str, Path]:
    """
    端到端分析 Pipeline 入口。

    执行流程：
    1. 读取 HDFS 上的原始 CSV 文件（user_profiles.csv + daily_usage.csv）
    2. 调用 build_monthly_user_summary() 进行月度聚合和标签计算
    3. 调用 build_report_tables() 生成四张统计报表
    4. 将所有结果写入 output_dir/reports/ 目录

    参数:
        spark: SparkSession 对象
        profile_path: 用户画像 CSV 的 HDFS 路径
        usage_path: 日行为 CSV 的 HDFS 路径
        output_dir: 输出根目录
    返回:
        {报表名: 文件路径} 的字典
    """
    output_base = Path(output_dir)

    # 步骤1：读取数据
    # header=True → 首行作为列名
    # inferSchema=True → 自动推断列类型（整型/浮点/字符串）
    raw_profiles = spark.read.option('header', True).csv(profile_path, inferSchema=True)
    usage_df = spark.read.option('header', True).csv(usage_path, inferSchema=True)

    # 步骤2：月度聚合 + 标签计算
    summary_df = build_monthly_user_summary(usage_df).cache()
    # .cache() 将计算结果缓存到内存，后续多次使用避免重复计算

    # 步骤3：生成统计报表
    report_tables = build_report_tables(summary_df)

    # 步骤4：写入结果文件
    outputs: dict[str, Path] = {}
    outputs['monthly_summary'] = write_dataframe_as_single_csv(
        summary_df.orderBy('user_id', 'month'),
        output_base / 'reports' / 'monthly_summary.csv',
    )
    for name, report_df in report_tables.items():
        outputs[name] = write_dataframe_as_single_csv(
            report_df,
            output_base / 'reports' / f'{name}.csv',
        )
    # 同时保存一份用户画像快照（方便报告中引用）
    outputs['user_profiles_copy'] = write_dataframe_as_single_csv(
        raw_profiles.orderBy('user_id'),
        output_base / 'reports' / 'user_profiles_snapshot.csv',
    )
    return outputs
