CREATE DATABASE IF NOT EXISTS telecom_analysis;
USE telecom_analysis;

DROP TABLE IF EXISTS user_profiles;
CREATE EXTERNAL TABLE user_profiles (
  user_id STRING,
  province STRING,
  city STRING,
  gender STRING,
  age INT,
  package_type STRING,
  plan_price INT,
  device_type STRING,
  customer_level STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION 'hdfs://namenode:9000/telecom/raw/user_profiles'
TBLPROPERTIES ('skip.header.line.count'='1');

DROP TABLE IF EXISTS daily_usage;
CREATE EXTERNAL TABLE daily_usage (
  event_date STRING,
  user_id STRING,
  province STRING,
  package_type STRING,
  plan_price INT,
  login_count INT,
  call_count INT,
  call_duration_min DOUBLE,
  sms_count INT,
  data_usage_mb DOUBLE,
  night_data_mb DOUBLE,
  video_data_mb DOUBLE,
  music_data_mb DOUBLE,
  recharge_amount DOUBLE,
  complaint_count INT,
  arrears_flag INT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION 'hdfs://namenode:9000/telecom/raw/daily_usage'
TBLPROPERTIES ('skip.header.line.count'='1');
