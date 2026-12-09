# Governed Financial Risk & Transaction Analytics Pipeline — Presentation Outline

## Slide 1: Title & Executive Summary
- Project: Governed Financial Risk & Transaction Analytics Pipeline (casmgbaria/governed-finrisk-pipeline)
- Objective: End-to-end, reproducible analytics pipeline across AWS, Databricks, and Snowflake with automated quality checks, SCD Type 2 history, and PII-safe BI access.

## Slide 2: Problem & Business Objective
- Fragmented ingestion across GRC/Risk REST APIs, relational ledger tables, and flat files.
- High cost and risk from full table reloads, duplicate events, and silent schema/type drift.
- Strict requirement to enforce least-privilege access and prevent raw PII leakage to BI consumers.

## Slide 3: End-to-End Architecture & Tech Stack
- Sources: REST API (GRC/Risk), PostgreSQL ledger, and flat files.
- Ingestion & Processing: Python extraction with schema contract validation/quarantine + Databricks/PySpark loading into Snowflake RAW.
- Warehouse & Modeling: Snowflake + dbt (staging, intermediate, marts, and snapshots) + Terraform IaC + CI/CD workflows.

## Slide 4: Hands-On Engineering Contributions
- Provisioned Snowflake RBAC roles, warehouses, databases, schemas, and Terraform variables (infra/terraform/).
- Built incremental DB extraction and record schema validation/quarantine helpers (ingestion/).
- Authored 3-layer dbt models, incremental MERGE fact logic, SCD Type 2 snapshots, schema tests, and a masked BI view (dbt_finrisk/).

## Slide 5: Key Technical Decisions & Trade-Offs
- Incremental MERGE with 24-hour lookback: Balances compute cost efficiency with resilience to late-arriving records.
- SCD Type 2 Snapshots (snp_customer_risk_tier): Preserves point-in-time risk-tier history for auditability.
- RBAC + Masked BI Views: Separates transformer, analyst, and BI reader permissions while hiding raw PII.

## Slide 6: Challenges & Resolutions
- Malformed or out-of-range payloads: Caught via schema validation and routed to quarantine rather than corrupting downstream marts.
- Duplicate/late events: Deduplicated deterministically using window functions (row_number()) in intermediate modeling.
- Role/privilege sprawl: Enforced explicit grants per role and schema in Terraform.

## Slide 7: Outcomes & Next Steps
- Delivered: Modular IaC, validated ingestion helpers, tested dbt models/snapshots, CI/CD checks, and interview walkthrough docs.
- Next Steps: Connect live environment credentials/secrets, expand unit and integration test coverage, and add automated failure alerts.