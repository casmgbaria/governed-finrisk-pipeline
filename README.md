# Governed Financial Risk & Transaction Analytics Pipeline

An end-to-end data engineering portfolio project built around **AWS**, **Databricks (PySpark)**, **Snowflake**, **dbt**, **Python**, and **Terraform**. It demonstrates resilient API ingestion with record quarantine, distributed loading, incremental fact modeling, Slowly Changing Dimension Type 2 (SCD2) risk-tier tracking, role-based access control (RBAC), and PII masking for downstream analytics.

---

## Architecture Overview

```text
[Risk & Transaction API]
        │  Paginated requests, retries/backoff, validation & quarantine
        ▼
[Python Extractor] (ingestion/extractors/api_extractor.py)
        │
        ▼
[AWS S3 Lakehouse] (infra/terraform/main.tf — public access blocked)
        │
        ▼
[Databricks PySpark Loader] (databricks/load_raw_to_snowflake.py)
        │
        ▼
[Snowflake Warehouse] (FINRISK_TRANSFORM_WH + RBAC roles)
        │
        ▼
[dbt Layer] (dbt_finrisk/)
  ├── Snapshots: snp_customer_risk_tier (SCD Type 2 on risk_tier, status, region_code)
  ├── Marts:     fct_risk_assessments (incremental merge + 2-hr lookback + dedup)
  └── BI View:   vw_risk_summary_bi (masked account identifiers for analytics)
```

---

## Repository Structure

* `infra/terraform/main.tf` — Declarative infrastructure for AWS S3 lakehouse storage (with public access blocks) and Snowflake compute warehouse and RBAC roles.
* `ingestion/extractors/api_extractor.py` — Paginated API client with retry/backoff handling, schema/required-field checks, quarantine routing, and ingestion timestamps.
* `databricks/load_raw_to_snowflake.py` — PySpark ingestion/loading job transferring raw/staged data into Snowflake.
* `dbt_finrisk/` — `dbt` project containing incremental fact models (`fct_risk_assessments`), SCD Type 2 snapshots (`snp_customer_risk_tier`), governed BI views (`vw_risk_summary_bi`), and data quality tests (`schema.yml`).
* `.github/workflows/finrisk_pipeline.yml` — Automated CI/CD validation (`compileall`, `ruff`, `terraform validate`, `dbt parse`) and scheduled/manual pipeline execution.

---

## Governance, Data Quality & Reliability Controls

* **Idempotency & Late-Arriving Data:** Incremental `merge` logic keyed on `assessment_id` with a lookback window and `row_number()` deduplication ordered by `updated_at DESC` prevents duplicate facts when late events arrive.
* **Historical Auditability (SCD Type 2):** `snp_customer_risk_tier` tracks changes across `risk_tier`, `status`, and `region_code` while handling hard deletes cleanly (`invalidate_hard_deletes=True`).
* **PII Masking & Least Privilege:** `vw_risk_summary_bi` masks sensitive account identifiers (`ACCT-****` + last 4 characters) for BI consumers, while Terraform separates transformation and analyst roles and configures auto-suspending warehouse compute.
* **Quarantine & Assertions:** Malformed records are isolated with failure reasons rather than silently dropped or breaking valid batches, and `dbt test` enforces schema and integrity rules.

---

## Automation Status & Roadmap

* **Implemented:** Modular ingestion, PySpark loading, incremental/SCD2 modeling, governance views/RBAC, Terraform base config, and GitHub Actions workflow template.
* **Next Production Hardening Steps:**
  1. Connect live credentials/secrets via GitHub Secrets or AWS Secrets Manager / Databricks Secret Scopes.
  2. Add automated failure notifications (Slack/email/PagerDuty) on `dbt test` failures or quarantine spikes.
  3. Expand unit tests for edge cases (empty pages, rate-limit bursts, schema drift, and late-arriving out-of-order updates).