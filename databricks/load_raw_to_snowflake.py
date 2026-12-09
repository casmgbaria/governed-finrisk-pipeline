import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def get_spark_session() -> SparkSession:
    return (
        SparkSession.builder
        .appName("FinRiskRawToSnowflake")
        .getOrCreate()
    )


def run_raw_load(spark: SparkSession, s3_input_path: str, sf_options: dict) -> None:
    df_raw = (
        spark.read
        .parquet(s3_input_path)
        .withColumn("assessment_id", F.col("assessment_id").cast("string"))
        .withColumn("entity_id", F.col("entity_id").cast("string"))
        .withColumn("risk_score", F.col("risk_score").cast("double"))
        .withColumn("status", F.upper(F.trim(F.col("status"))))
        .withColumn("updated_at", F.to_timestamp(F.col("updated_at")))
        .withColumn("_loaded_at", F.current_timestamp())
    )

    df_deduped = (
        df_raw
        .filter(F.col("assessment_id").isNotNull() & F.col("updated_at").isNotNull())
        .dropDuplicates(["assessment_id", "updated_at"])
    )

    row_count = df_deduped.count()
    print(f"Writing {row_count} deduplicated records to Snowflake RAW table...")

    (
        df_deduped.write
        .format("net.snowflake.spark.snowflake")
        .options(**sf_options)
        .option("dbtable", "RAW.GRC_RISK_ASSESSMENTS_RAW")
        .mode("append")
        .save()
    )


if __name__ == "__main__":
    spark_sess = get_spark_session()
    snowflake_opts = {
        "sfURL": os.environ.get("SNOWFLAKE_URL", "example.snowflakecomputing.com"),
        "sfUser": os.environ.get("SNOWFLAKE_USER", "ETL_SERVICE_USER"),
        "sfRole": os.environ.get("SNOWFLAKE_ROLE", "FINRISK_DBT_TRANSFORMER_ROLE"),
        "sfWarehouse": os.environ.get("SNOWFLAKE_WAREHOUSE", "FINRISK_TRANSFORM_WH"),
        "sfDatabase": os.environ.get("SNOWFLAKE_DATABASE", "FINRISK_DW"),
        "sfSchema": "RAW",
    }
    input_uri = os.environ.get("S3_RAW_PATH", "s3a://dev-finrisk-lakehouse/raw/grc_assessments/")
    run_raw_load(spark_sess, input_uri, snowflake_opts)
