from pathlib import Path

import pytest
from pyspark.sql import SparkSession


@pytest.fixture(scope='session')
def spark_session() -> SparkSession:
    spark = (
        SparkSession.builder.master('local[2]')
        .appName('telecom-analysis-tests')
        .config('spark.ui.enabled', 'false')
        .config('spark.sql.shuffle.partitions', '2')
        .getOrCreate()
    )
    yield spark
    spark.stop()


@pytest.fixture
def output_dir(tmp_path: Path) -> Path:
    output = tmp_path / 'output'
    output.mkdir(parents=True, exist_ok=True)
    return output
