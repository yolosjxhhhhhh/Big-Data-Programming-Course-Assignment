#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/opt/project"
JDBC_URL="jdbc:hive2://hive-server:10000/default"
OUTPUT_FILE="output/reports/hive_query_results.txt"

mkdir -p output/reports
{
  docker compose exec -T hive-server /opt/hive/bin/beeline -u "${JDBC_URL}" -n hive -e 'show databases;'
  docker compose exec -T hive-server /opt/hive/bin/beeline -u "${JDBC_URL}" -n hive -f "${PROJECT_DIR}/sql/create_tables.sql"
  docker compose exec -T hive-server /opt/hive/bin/beeline -u "${JDBC_URL}" -n hive -f "${PROJECT_DIR}/sql/queries.sql"
} | tee "${OUTPUT_FILE}"
