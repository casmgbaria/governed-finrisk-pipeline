# Screen-Share Walkthrough, Interview Q&A & Production Roadmap

## 1. 6-Minute Screen-Share Walkthrough Script

* **0:00–1:00 | Big Picture & Architecture (`README.md`)**
  * Introduce the business goal: trustworthy, auditable financial risk and transaction analytics with strict PII protection and clear ownership boundaries.
  * Trace the path from API ingestion -> S3/PySpark -> Snowflake -> dbt models/snapshots -> governed BI views.
* **1:00–2:15 | Resilient Ingestion & Quarantine (`ingestion/extractors/api_extractor.py`)**
  * Walk through pagination, transient error retries (`429` / `5xx`), required-field checks, and quarantine routing.
  * Emphasize why quarantining bad payloads beats crashing the entire batch or silently dropping bad rows.
* **2:15–3:30 | Distributed Load & Infrastructure (`databricks/load_raw_to_snowflake.py`, `infra/terraform/main.tf`)**
  * Show how PySpark handles warehouse loading and how Terraform codifies S3 public-access blocks, Snowflake roles, and warehouse compute settings.
* **3:30–5:00 | Incremental Modeling, SCD2 & Governance (`dbt_finrisk/`)**
  * Highlight `fct_risk_assessments` (incremental merge, clustering, lookback window, and deduplication), `snp_customer_risk_tier` (SCD Type 2 tracking), `vw_risk_summary_bi` (account masking), and `schema.yml` tests.
* **5:00–6:00 | Automation, Trade-Offs & Next Steps (`.github/workflows/finrisk_pipeline.yml`)**
  * Show how scheduled/manual orchestration and PR checks tie the pieces together, then outline production hardening priorities.

---

## 2. Likely Interview Questions & Strong Answers

### "How do you handle duplicate records or late-arriving transactions?"
* **Answer:** Use idempotent writes—keying incremental merges on `assessment_id`, applying a lookback window for late-arriving updates, and deduplicating with `ROW_NUMBER()` ordered by `updated_at DESC` (or ingestion priority) so re-runs produce the same deterministic state.

### "Why use an SCD Type 2 snapshot instead of overwriting the current risk tier?"
* **Answer:** Financial risk and compliance analysis often needs *point-in-time* truth—knowing what a customer's `risk_tier` or `status` was when a transaction occurred, not just what it is today. A snapshot preserves `dbt_valid_from` and `dbt_valid_to` history.

### "How is sensitive data or PII protected?"
* **Answer:** Combine least-privilege RBAC and compute isolation in Snowflake/Terraform with governed reporting views (`vw_risk_summary_bi`) that mask sensitive identifiers (such as showing only the last four digits of an account token) so BI users only see what their role requires.

### "What happens if an upstream API payload is malformed or a dbt test fails?"
* **Answer:** Invalid records are routed to a quarantine path with diagnostic context so valid records can still be processed safely, while `dbt test` acts as a quality gate in CI/CD and scheduled runs to catch null keys, broken uniqueness, or unexpected values before downstream reporting relies on bad data.

---

## 3. Next Steps After the Core Pipeline

1. **Wire Up Live Secrets & Environments:** Configure dev/staging/prod environment separation and store API keys, Snowflake credentials, and AWS roles in secret managers rather than plaintext configs.
2. **Add Observability & Alerting:** Track row counts, quarantine volume trends, job duration, and `dbt test` outcomes, sending alerts when quarantine counts spike or freshness SLAs slip.
3. **Expand Automated Testing:** Add `pytest` unit tests for the extractor's pagination, retry, and quarantine logic, plus `dbt` source freshness and custom singular tests for business invariants (such as non-negative amounts or valid score ranges).
4. **Evaluate Streaming / Dynamic Masking:** If latency requirements tighten from batch/micro-batch to near-real-time, evaluate streaming ingestion or Snowflake dynamic masking policies alongside view-level governance.