-- ============================================================
-- 电信用户行为分析 —— Hive 查询 SQL
--
-- 查询目标：通过 Hive 外部表对 HDFS 上的原始日行为数据执行
-- 结构化 SQL 查询，补充 Spark 聚合分析之外的多维统计能力。
-- 每条查询都配有业务含义说明和预期输出格式。
-- ============================================================

-- 指定使用的数据库
USE telecom_analysis;

-- ============================================================
-- 查询 1：各套餐活跃用户数统计
-- 业务含义：统计每种套餐类型有多少活跃用户，用于了解套餐分布
-- 过滤条件：WHERE package_type <> 'package_type'
--   这是 CSV 表头行被误读为数据的兼容处理
--   当 Hive 的 skip.header.line.count 未生效时，
--   CSV 首行（表头）会被当作一行数据，通过此条件过滤掉
-- ============================================================
SELECT package_type, COUNT(DISTINCT user_id) AS active_users
FROM daily_usage
WHERE package_type <> 'package_type'
GROUP BY package_type
ORDER BY active_users DESC;

-- ============================================================
-- 查询 2：各省平均日流量排名
-- 业务含义：按省份计算每用户日均流量，用于地域运营分析
-- ROUND(..., 2) 保留两位小数，提高结果可读性
-- ============================================================
SELECT province, ROUND(AVG(data_usage_mb), 2) AS avg_data_usage_mb
FROM daily_usage
WHERE province <> 'province'
GROUP BY province
ORDER BY avg_data_usage_mb DESC;

-- ============================================================
-- 查询 3：各套餐平均通话时长
-- 业务含义：对比不同套餐用户的通话行为差异
-- 高套餐用户的通话时长是否真的更高？
-- ============================================================
SELECT package_type, ROUND(AVG(call_duration_min), 2) AS avg_call_duration_min
FROM daily_usage
WHERE package_type <> 'package_type'
GROUP BY package_type
ORDER BY avg_call_duration_min DESC;

-- ============================================================
-- 查询 4：各省欠费与投诉统计
-- 业务含义：按省份汇总欠费天数与投诉记录数，识别高风险地区
-- CASE WHEN ... THEN 1 ELSE 0 END：将标记字段转为可求和的 0/1 值
-- ============================================================
SELECT
  province,
  SUM(CASE WHEN arrears_flag = 1 THEN 1 ELSE 0 END) AS arrears_days,
  SUM(CASE WHEN complaint_count > 0 THEN 1 ELSE 0 END) AS complaint_records
FROM daily_usage
WHERE province <> 'province'
GROUP BY province
ORDER BY arrears_days DESC, complaint_records DESC;
