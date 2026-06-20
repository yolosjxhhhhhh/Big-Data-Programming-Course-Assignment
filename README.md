# 基于Spark框架的电信用户行为分析设计与实现

这是一个面向《大数据编程》课程设计的本地可运行项目，目标是在 **WSL2 + Docker** 环境中完成：

- 电信用户行为样例数据生成
- HDFS 分布式存储
- Spark 数据分析
- Hive SQL 查询
- 图表导出与报告支撑

---

## 1. 目录结构

```text
telecom_analysis/
├─ config/                  # Hadoop / Hive 配置
├─ data/
│  ├─ raw/                  # 原始 CSV 数据
│  └─ processed/            # 可选处理结果
├─ output/
│  ├─ reports/              # Spark 导出的汇总 CSV
│  └─ charts/               # 图表 PNG
├─ scripts/                 # 生成数据、跑 Spark、跑 Hive 的脚本
├─ sql/                     # Hive 建表与查询 SQL
├─ src/telecom_project/     # Python / PySpark 代码
└─ tests/                   # pytest 测试
```

---

## 2. 本地测试环境

由于项目目录位于 `/mnt/f`（Windows 挂载盘），建议将 Python 虚拟环境创建在 Linux 本地目录，例如 `/tmp/telecom_analysis_venv`。

### 建议命令

```bash
python3 -m venv /tmp/telecom_analysis_venv
. /tmp/telecom_analysis_venv/bin/activate
pip install pandas==2.2.3 matplotlib==3.10.8 pytest==8.4.1 pyspark==3.5.0
cd /mnt/f/daxue/kechengsheji/dashujubiancheng/telecom_analysis
PYTHONPATH=src pytest tests -q
```

---

## 3. 运行顺序

### 第一步：生成样例数据

```bash
cd /mnt/f/daxue/kechengsheji/dashujubiancheng/telecom_analysis
PYTHONPATH=src python scripts/generate_sample_data.py --user-count 200 --days 30 --output-dir data/raw
```

生成文件：

- `data/raw/user_profiles.csv`
- `data/raw/daily_usage.csv`

### 第二步：启动本地伪分布式环境

```bash
docker compose up -d
```

可访问：

- HDFS NameNode UI: <http://localhost:9870>
- Spark Master UI: <http://localhost:8080>
- Spark Worker UI: <http://localhost:8081>
- HiveServer2: `localhost:10000`

### 第三步：上传数据到 HDFS

```bash
bash scripts/upload_to_hdfs.sh
```

### 第四步：运行 Spark 分析

```bash
bash scripts/run_spark_job.sh
```

输出目录：

- `output/reports/monthly_summary.csv`
- `output/reports/activity_distribution.csv`
- `output/reports/package_fit_distribution.csv`
- `output/reports/province_avg_data_usage.csv`
- `output/reports/anomaly_distribution.csv`

### 第五步：导出图表

```bash
PYTHONPATH=src python scripts/render_charts.py --summary-dir output/reports --chart-dir output/charts
```

### 第六步：执行 Hive 查询

```bash
bash scripts/run_hive_queries.sh
```

---

## 4. 不依赖 Docker 的本地 Spark 验证

如果你只是想快速验证 Python / PySpark 逻辑，可以直接本地跑：

```bash
PYTHONPATH=src python scripts/run_local_pipeline.py \
  --profile-path data/raw/user_profiles.csv \
  --usage-path data/raw/daily_usage.csv \
  --output-dir output \
  --master local[2]
```

---

## 5. 报告建议截图点

适合放到课设报告中的截图：

1. `docker compose ps` 结果
2. HDFS NameNode Web UI
3. Spark Master / Worker Web UI
4. 原始 CSV 数据预览
5. Spark 输出的汇总 CSV
6. Hive 查询结果
7. `output/charts/` 中的 4 张图

---

## 6. 报告章节映射建议

### （1）实验环境

- WSL2
- Docker Compose
- HDFS
- Spark 3.5
- Hive 4.0
- Python 3.12

### （2）数据集介绍

- `user_profiles.csv`
- `daily_usage.csv`
- 字段设计说明

### （3）数据预处理

- 缺失值控制
- 数值非负约束
- 时间字段规范化
- 异常样本保留策略

### （4）数据存储

- 原始数据上传 HDFS
- Hive 外部表映射 HDFS 目录

### （5）编程实现

- 规则函数
- 数据生成脚本
- Spark 聚合分析
- 图表脚本

### （6）在分布式系统中运行程序

- Docker 集群启动
- Spark 提交作业
- HDFS 数据访问

### （7）数据查询

- Hive SQL 查询示例
- 套餐、地域、欠费和投诉分析

### （8）数据可视化

- 活跃度分布图
- 套餐匹配图
- 省份平均流量图
- 异常行为分布图

---

## 7. 备注

- 若 Hive 运行时有兼容性问题，可以先保留 HDFS + Spark 主链路完成课程设计，再将 Hive 查询作为增强部分展示。
- 若图表需要中文显示，可以在本机安装中文字体后再将 `visualize.py` 的标题替换回中文版本。
