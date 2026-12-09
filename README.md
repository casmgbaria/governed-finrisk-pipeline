# Governed Financial Risk & Transaction Analytics Pipeline

End-to-end data engineering reference architecture demonstrating governed ingestion, lakehouse loading, dimensional/SCD2 modeling, data quality gates, and PII/RBAC controls.

## Architecture Flow
1. **Ingestion (`ingestion/extractors/api_extractor.py`)**: Python extractor with exponential backoff retries, cursor pagination, schema contract checks, and quarantine routing for malformed payloads.
2. **Lakehouse & Raw Load (`databricks/load_raw_to_snowflake.py`)**: PySpark processing job casting types, normalizing statuses, deduplicating records, and loading Snowflake `RAW` tables.
3. **Transformation & Governance (`dbt_finrisk/`)**: Incremental `MERGE` fact models, SCD Type 2 snapshots (`snp_customer_risk_tier.sql`), `dbt test` quality assertions, and PII-safe BI views (`vw_risk_summary_bi.sql`).
4. **Infrastructure as Code (`infra/terraform/main.tf`)**: S3 bucket/public-access guardrails and Snowflake warehouse/RBAC role definitions.
