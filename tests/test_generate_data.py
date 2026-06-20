from telecom_project.generate_data import generate_daily_usage, generate_user_profiles


def test_generate_user_profiles_returns_unique_ids_and_expected_count():
    profiles = generate_user_profiles(user_count=8, seed=7)
    assert len(profiles) == 8
    assert profiles["user_id"].is_unique
    assert {"province", "city", "package_type", "plan_price"}.issubset(profiles.columns)


def test_generate_daily_usage_matches_user_count_times_days():
    profiles = generate_user_profiles(user_count=3, seed=11)
    usage = generate_daily_usage(profiles=profiles, days=5, seed=11)
    assert len(usage) == 15
    assert {"event_date", "call_count", "data_usage_mb", "night_data_mb"}.issubset(usage.columns)
    assert (usage["data_usage_mb"] >= usage["night_data_mb"]).all()
    assert (usage["call_duration_min"] >= 0).all()
