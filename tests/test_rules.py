from telecom_project.rules import classify_activity_level, detect_anomaly_tags, evaluate_package_fit


def test_classify_activity_level_high_when_events_and_data_are_large():
    result = classify_activity_level(total_events=120, data_usage_mb=9_500, login_days=26)
    assert result == "high"


def test_classify_activity_level_silent_when_no_usage():
    result = classify_activity_level(total_events=0, data_usage_mb=0, login_days=0)
    assert result == "silent"


def test_evaluate_package_fit_flags_under_supplied_users():
    result = evaluate_package_fit(plan_price=39, data_usage_mb=22_000, call_duration_min=420)
    assert result == "under_supplied"


def test_detect_anomaly_tags_combines_multiple_risks():
    result = detect_anomaly_tags(
        call_count=42,
        data_usage_mb=8_500,
        night_data_mb=7_200,
        complaint_count=2,
        arrears_flag=1,
    )
    assert set(result) == {
        "abnormal_night_usage",
        "high_risk_arrears",
        "suspicious_call_burst",
    }
