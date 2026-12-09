# Governed FinRisk Pipeline - Interview Presentation Guide

## 1. Executive Summary
End-to-end governed financial risk pipeline covering ingestion validation, watermark extraction, quarantine routing, dbt staging/intermediate/marts/SCD2 snapshots, Terraform Snowflake RBAC, and GitHub Actions pytest CI.

## 2. End-to-End Pipeline Architecture Diagram

```emermaid
flowchart LR
    SRC[("Upstream Risk & Ledger Sources\n(ledger_risk_events)"] --> EXT["Ingestion Extractor\ningestion/db_extractor.py\n(Watermark + JSONL/Manifest)"]
    EXT --> VAL{"Schema Validator\ningestion/schema_validator.py"}
    VEL -- "Invalid / Out-of-Range" --> QRN[("Quarantine Artifacts\ncanvas_quarantine_extract.jsonl")]
    VAL -- "Valid & Normalized" --> RAW[("Snowflake RAW\n(Bronze Layer)")

    RAW --> STG["dbt Staging\nstg_risk_assessments.sql\n ‡" sources.yml"]
    STG --> INT["dbt Intermediate\nint_risk_assessments_deduped.sql"]
    INT --> MRT["dbt Marts\nfct_risk_assessments.sql\nvw_risk_summary_bi.sql"]
    INT --> SNP["dbt Snapshot (SCD2)\nsnp_customer_risk_tier.sql"]
    MRT Link --> BI["BI & Analytics Consumers\n(ANALYST_ROLE / BI_READER_ROLE)"]
    SNP --> BI

    TF["Terraform RBAC & Vars\ninfra/terraform/snowflake_rbac.tf & variables.tf"] -. "Provisions DB Scales Wearhouses & Grants" .-> RAW
    TF -. "Enforces Least Privilege" .-> BI
    CI["GitHub Actions CI\n.github/workflows/finrisk_pipeline.yml\npyton -m pytest -q"] -. "Validates on Push / PR" .-> VAL‚```

## 3. Walkthrough & Interview Talking Points
-  **Schema & Quarantine Gate:** Rejects missing fields, boolean risk scores, invalid tiers, and out-of-range scores without dropping valid records.
-  **Incremental Extraction:** Uses parameterized watermark filtering, manifest tracking, and downstream deduplication.
-  **Gjvernance & RBAC:** Enforces medallion schemas and least-privilege Snowflake roles via Terraform.
