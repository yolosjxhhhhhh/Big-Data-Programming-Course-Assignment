from pyspark.sql import Row

from telecom_project.spark_pipeline import build_monthly_user_summary


def test_build_monthly_user_summary_aggregates_metrics_per_user_month(spark_session):
    usage_df = spark_session.createDataFrame(
        [
            Row(
                event_date="2026-01-01",
                user_id="U0001",
                province="北京",
                package_type="畅享套餐",
                plan_price=99,
                login_count=3,
                call_count=4,
                call_duration_min=12.0,
                sms_count=2,
                data_usage_mb=300.0,
                night_data_mb=120.0,
                video_data_mb=120.0,
                music_data_mb=40.0,
                recharge_amount=10.0,
                complaint_count=0,
                arrears_flag=0,
            ),
            Row(
                event_date="2026-01-02",
                user_id="U0001",
                province="北京",
                package_type="畅享套餐",
                plan_price=99,
                login_count=2,
                call_count=6,
                call_duration_min=30.0,
                sms_count=1,
                data_usage_mb=500.0,
                night_data_mb=200.0,
                video_data_mb=160.0,
                music_data_mb=50.0,
                recharge_amount=0.0,
                complaint_count=1,
                arrears_flag=0,
            ),
        ]
    )

    summary = build_monthly_user_summary(usage_df)
    row = summary.collect()[0].asDict()

    assert row["user_id"] == "U0001"
    assert row["month"] == "2026-01"
    assert row["total_call_count"] == 10
    assert round(row["total_data_usage_mb"], 2) == 800.0
    assert row["activity_level"] == "low"
