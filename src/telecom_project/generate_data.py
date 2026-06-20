"""Generate reproducible telecom sample datasets for the course design."""

from __future__ import annotations

import random
from datetime import date, timedelta
from typing import Iterable

import pandas as pd


PROVINCE_CITY_MAP = {
    '北京': ['北京'],
    '上海': ['上海'],
    '广东': ['广州', '深圳', '东莞'],
    '浙江': ['杭州', '宁波', '温州'],
    '四川': ['成都', '绵阳'],
    '湖北': ['武汉', '宜昌'],
}

PACKAGE_OPTIONS = [
    ('畅享套餐', 39),
    ('畅享套餐', 59),
    ('尊享套餐', 99),
    ('尊享套餐', 129),
]

DEVICE_TYPES = ['Android', 'iPhone', 'HarmonyOS']
CUSTOMER_LEVELS = ['普通', '银卡', '金卡']
GENDERS = ['男', '女']


def generate_user_profiles(user_count: int = 200, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    province_list = list(PROVINCE_CITY_MAP.keys())
    for idx in range(1, user_count + 1):
        province = rng.choice(province_list)
        city = rng.choice(PROVINCE_CITY_MAP[province])
        package_type, plan_price = rng.choice(PACKAGE_OPTIONS)
        rows.append(
            {
                'user_id': f'U{idx:04d}',
                'province': province,
                'city': city,
                'gender': rng.choice(GENDERS),
                'age': rng.randint(18, 60),
                'package_type': package_type,
                'plan_price': plan_price,
                'device_type': rng.choice(DEVICE_TYPES),
                'customer_level': rng.choice(CUSTOMER_LEVELS),
            }
        )
    return pd.DataFrame(rows)


def _base_metrics(plan_price: float) -> tuple[int, float, float]:
    if plan_price <= 39:
        return 1, 200.0 / 30.0, 6_144.0 / 30.0
    if plan_price <= 59:
        return 2, 320.0 / 30.0, 12_288.0 / 30.0
    if plan_price <= 99:
        return 2, 520.0 / 30.0, 20_480.0 / 30.0
    return 3, 800.0 / 30.0, 30_720.0 / 30.0


def generate_daily_usage(profiles: pd.DataFrame, days: int = 30, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    start = date(2026, 1, 1)
    rows = []
    for offset in range(days):
        current = start + timedelta(days=offset)
        for profile in profiles.to_dict(orient='records'):
            base_login, base_call_min, base_data = _base_metrics(float(profile['plan_price']))
            behavior_bucket = int(str(profile['user_id'])[1:]) % 5
            usage_scale = [0.35, 0.65, 0.9, 1.15, 1.45][behavior_bucket]
            engagement_scale = [0.55, 0.8, 1.0, 1.2, 1.5][behavior_bucket]

            call_count = max(0, int(rng.gauss(base_login * engagement_scale + 0.8, 0.9)))
            login_count = max(0, int(rng.gauss(base_login * 0.9 * engagement_scale + 0.5, 0.8)))
            sms_count = max(0, int(rng.gauss(base_login * 0.8 * engagement_scale + 0.4, 0.8)))
            call_duration = max(
                0.0,
                round(rng.gauss(base_call_min * usage_scale, max(1.0, base_call_min * 0.20)), 2),
            )
            data_usage = max(
                20.0,
                round(rng.gauss(base_data * usage_scale, max(8.0, base_data * 0.18)), 2),
            )
            if behavior_bucket == 4 and rng.random() < 0.28:
                night_ratio = min(0.90, max(0.55, rng.random() * 0.25 + 0.55))
            else:
                night_ratio = min(0.68, max(0.08, rng.random() * 0.38 + 0.10))
            night_data = round(data_usage * night_ratio, 2)
            video_data = round(data_usage * min(0.7, 0.25 + rng.random() * 0.35), 2)
            music_data = round(data_usage * min(0.25, 0.05 + rng.random() * 0.15), 2)
            recharge_amount = round(max(0.0, rng.gauss(profile['plan_price'] * 0.25, 10.0)), 2)
            complaint_count = 1 if rng.random() < 0.04 else 0
            arrears_flag = 1 if (recharge_amount < profile['plan_price'] * 0.12 and rng.random() < 0.2) else 0
            rows.append(
                {
                    'event_date': current.isoformat(),
                    'user_id': profile['user_id'],
                    'province': profile['province'],
                    'package_type': profile['package_type'],
                    'plan_price': profile['plan_price'],
                    'login_count': login_count,
                    'call_count': call_count,
                    'call_duration_min': call_duration,
                    'sms_count': sms_count,
                    'data_usage_mb': data_usage,
                    'night_data_mb': min(night_data, data_usage),
                    'video_data_mb': min(video_data, data_usage),
                    'music_data_mb': min(music_data, data_usage),
                    'recharge_amount': recharge_amount,
                    'complaint_count': complaint_count,
                    'arrears_flag': arrears_flag,
                }
            )
    return pd.DataFrame(rows)
