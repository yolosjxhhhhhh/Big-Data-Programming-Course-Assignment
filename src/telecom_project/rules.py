"""
电信用户行为分析 —— 业务规则模块

本模块定义了系统的三大核心分析逻辑，均以纯 Python 函数实现。
通过 PySpark UDF 注册后，这些函数被分发到各 Spark Worker 节点上并行执行。

业务规则的设计原则：
1. 阈值简单明确，便于在报告中解释
2. 每个规则独立判断，互不依赖
3. 返回值直接对应图表展示的类别标签
"""

from __future__ import annotations

from typing import List


def classify_activity_level(total_events: float, data_usage_mb: float, login_days: int) -> str:
    """
    根据月总事件量、月总流量和月登录天数，将用户划分为四个活跃度等级。

    判定逻辑（优先级从高到低）：
    - silent（沉默用户）：三项指标均为零，当月完全无行为记录
    - high（高活跃）  ：月事件量 >= 250 次 或 月流量 >= 9000 MB
    - medium（中活跃）：月事件量 >= 100 次 或 月流量 >= 3500 MB
    - low（低活跃）   ：其余有行为记录的用户

    参数:
        total_events: 月总事件量 = login_count + call_count + sms_count
        data_usage_mb: 月总流量消耗（MB）
        login_days: 当月登录天数
    返回:
        'silent' | 'high' | 'medium' | 'low'
    """
    if total_events <= 0 and data_usage_mb <= 0 and login_days <= 0:
        return 'silent'
    if total_events >= 250 or data_usage_mb >= 9_000:
        return 'high'
    if total_events >= 100 or data_usage_mb >= 3_500:
        return 'medium'
    return 'low'


def _plan_baseline(plan_price: float) -> tuple[float, float]:
    """
    根据套餐价格查询对应的套餐包含量基准值。

    各套餐的基准设计参考了国内运营商主流套餐规格：
    - 39元  → 6GB流量 + 200分钟通话
    - 59元  → 12GB流量 + 320分钟通话
    - 99元  → 20GB流量 + 520分钟通话
    - 129元 → 30GB流量 + 800分钟通话
    未知套餐 → 15GB流量 + 400分钟通话（默认值）

    参数:
        plan_price: 套餐月费（元）
    返回:
        (included_data_mb, included_call_min): 套餐包含的流量(MB)和通话时长(分钟)
    """
    mapping = {
        39: (6_144.0, 200.0),
        59: (12_288.0, 320.0),
        99: (20_480.0, 520.0),
        129: (30_720.0, 800.0),
    }
    return mapping.get(int(plan_price), (15_360.0, 400.0))


def evaluate_package_fit(plan_price: float, data_usage_mb: float, call_duration_min: float) -> str:
    """
    判断用户当前套餐与其实际用量的匹配程度。

    计算方式：
    1. 查询该套餐包含的流量和通话基准值
    2. 计算使用率 = max(实际流量/包含流量, 实际通话/包含通话)
    3. 根据使用率判定类别

    判定阈值：
    - under_supplied（套餐不足）：使用率 > 125%，套餐容量不够用，建议升级
    - over_supplied（套餐过剩） ：使用率 < 35%，套餐资源大量闲置，建议降级
    - balanced（套餐平衡）     ：使用率在 35%~125% 之间，套餐匹配度良好

    参数:
        plan_price: 套餐月费（元）
        data_usage_mb: 月实际流量使用量（MB）
        call_duration_min: 月实际通话时长（分钟）
    返回:
        'under_supplied' | 'over_supplied' | 'balanced'
    """
    # 查询该套餐的包含量基准
    included_data_mb, included_call_min = _plan_baseline(plan_price)
    # 计算流量使用率和通话使用率
    usage_ratio = data_usage_mb / max(included_data_mb, 1.0)    # 防止除零
    call_ratio = call_duration_min / max(included_call_min, 1.0)
    # 取两者的较大值作为综合使用压力
    pressure = max(usage_ratio, call_ratio)

    if pressure > 1.25:
        return 'under_supplied'   # 套餐容量不足，使用压力大
    if pressure < 0.35:
        return 'over_supplied'    # 套餐资源大量闲置
    return 'balanced'             # 使用量与套餐基本匹配


def detect_anomaly_tags(
    call_count: float,
    data_usage_mb: float,
    night_data_mb: float,
    complaint_count: float,
    arrears_flag: float,
) -> List[str]:
    """
    检测用户的异常行为标签。一个用户可能同时被标记多个标签。

    异常类型及判定条件：
    1. suspicious_call_burst（可疑呼叫爆发）：
       月通话次数 >= 40 次 —— 可能涉及骚扰或诈骗电话
    2. abnormal_night_usage（夜间异常流量）：
       夜间流量 >= 1500MB 且夜间流量占总流量比例 >= 65%
       —— 多数正常用户的夜间流量占比在 8%-38% 之间
    3. high_risk_arrears（高风险欠费）：
       当月有欠费记录 且 有投诉记录 —— 需要重点关注的风险用户

    参数:
        call_count: 月通话次数
        data_usage_mb: 月总流量（MB）
        night_data_mb: 月夜间流量（MB）
        complaint_count: 月投诉次数
        arrears_flag: 月欠费标记（1=有欠费，0=无）
    返回:
        异常标签列表（按字母排序），无异常时返回空列表
    """
    tags: list[str] = []
    # 规则1：通话次数异常高
    if call_count >= 40:
        tags.append('suspicious_call_burst')
    # 规则2：夜间流量占比异常
    if night_data_mb >= 1_500 and night_data_mb >= data_usage_mb * 0.65:
        tags.append('abnormal_night_usage')
    # 规则3：同时存在欠费和投诉
    if arrears_flag >= 1 and complaint_count >= 1:
        tags.append('high_risk_arrears')
    return sorted(tags)  # 排序保证输出一致性
