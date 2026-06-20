#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/opt/project"
RAW_ROOT="/telecom/raw"

docker compose exec -T namenode hdfs dfs -mkdir -p \
  "${RAW_ROOT}/user_profiles" \
  "${RAW_ROOT}/daily_usage" \
  /telecom/warehouse \
  /tmp/hive \
  /user/hive \
  /user/hive/tmp
docker compose exec -T namenode hdfs dfs -chmod -R 777 /user /user/hive /user/hive/tmp /telecom /telecom/warehouse
docker compose exec -T namenode hdfs dfs -chmod 1777 /tmp /tmp/hive
docker compose exec -T namenode hdfs dfs -put -f "${PROJECT_DIR}/data/raw/user_profiles.csv" "${RAW_ROOT}/user_profiles/"
docker compose exec -T namenode hdfs dfs -put -f "${PROJECT_DIR}/data/raw/daily_usage.csv" "${RAW_ROOT}/daily_usage/"
docker compose exec -T namenode hdfs dfs -ls -R /telecom
