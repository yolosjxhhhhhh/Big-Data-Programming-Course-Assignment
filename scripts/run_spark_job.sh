#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/opt/project"

docker compose exec -T -e PYTHONPATH=/opt/project/src spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --conf spark.hadoop.fs.defaultFS=hdfs://namenode:9000 \
  --conf spark.hadoop.dfs.client.use.datanode.hostname=true \
  --conf spark.executorEnv.PYTHONPATH=/opt/project/src \
  --conf spark.driverEnv.PYTHONPATH=/opt/project/src \
  "${PROJECT_DIR}/scripts/run_local_pipeline.py" \
  --master spark://spark-master:7077 \
  --profile-path hdfs://namenode:9000/telecom/raw/user_profiles/user_profiles.csv \
  --usage-path hdfs://namenode:9000/telecom/raw/daily_usage/daily_usage.csv \
  --output-dir "${PROJECT_DIR}/output"
