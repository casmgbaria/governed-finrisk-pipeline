resource "snowflake_warehouse" "transform_wh" {
  name           = upper("${var.project_prefix}_${var.environment}_TRANSFORM_WH")
  warehouse_size = var.transform_warehouse_size
  auto_suspend   = 60
  auto_resume    = true
  comment        = "Compute warehouse for dbt transformations and SCD2 snapshots"
}

resource "snowflake_warehouse" "analytics_wh" {
  name           = upper("${var.project_prefix}_${var.environment}_ANALYTICS_WH")
  warehouse_size = var.analytics_warehouse_size
  auto_suspend   = 60
  auto_resume    = true
  comment        = "Compute warehouse for analyst and BI reporting queries"
}

resource "snowflake_database" "finrisk_db" {
  name    = upper("${var.project_prefix}_${var.environment}_DB")
  comment = "Governed financial risk and transaction analytics warehouse"
}

resource "snowflake_schema" "raw_schema" {
  database   = snowflake_database.finrisk_db.name
  name       = "RAW"
  is_managed = false
  comment    = "Bronze ingestion landing zone loaded via Databricks/PySpark"
}

resource "snowflake_schema" "staging_schema" {
  database   = snowflake_database.finrisk_db.name
  name       = "STAGING"
  is_managed = true
  comment    = "Silver staging layer for typed and standardized records"
}

resource "snowflake_schema" "intermediate_schema" {
  database   = snowflake_database.finrisk_db.name
  name       = "INTERMEDIATE"
  is_managed = true
  comment    = "Silver intermediate layer for deduplication and risk logic"
}

resource "snowflake_schema" "marts_schema" {
  database   = snowflake_database.finrisk_db.name
  name       = "MARTS"
  is_managed = true
  comment    = "Gold dimensional models, snapshots, and governed BI views"
}

resource "snowflake_role" "transformer_role" {
  name    = upper("${var.project_prefix}_TRANSFORMER_ROLE")
  comment = "Service role for ingestion loading and dbt model/snapshot builds"
}

resource "snowflake_role" "analyst_role" {
  name    = upper("${var.project_prefix}_ANALYST_ROLE")
  comment = "Data analyst role with access to curated marts and snapshots"
}

resource "snowflake_role" "bi_reader_role" {
  name    = upper("${var.project_prefix}_BI_READER_ROLE")
  comment = "Least-privilege BI role restricted to PII-masked reporting views"
}

resource "snowflake_warehouse_grant" "transformer_wh_grant" {
  warehouse_name = snowflake_warehouse.transform_wh.name
  roles          = [snowflake_role.transformer_role.name]
  privilege      = "USAGE"
}

resource "snowflake_warehouse_grant" "analytics_wh_grants" {
  warehouse_name = snowflake_warehouse.analytics_wh.name
  roles          = [snowflake_role.analyst_role.name, snowflake_role.bi_reader_role.name]
  privilege      = "USAGE"
}

resource "snowflake_database_grant" "db_usage" {
  database_name = snowflake_database.finrisk_db.name
  roles         = [
    snowflake_role.transformer_role.name,
    snowflake_role.analyst_role.name,
    snowflake_role.bi_reader_role.name,
  ]
  privilege = "USAGE"
}

resource "snowflake_schema_grant" "transformer_schemas" {
  for_each = toset([
    snowflake_schema.raw_schema.name,
    snowflake_schema.staging_schema.name,
    snowflake_schema.intermediate_schema.name,
    snowflake_schema.marts_schema.name,
  ])
  database_name = snowflake_database.finrisk_db.name
  schema_name   = each.value
  roles         = [snowflake_role.transformer_role.name]
  privilege     = "ALL PRIVILEGES"
}

resource "snowflake_schema_grant" "analyst_marts_usage" {
  database_name = snowflake_database.finrisk_db.name
  schema_name   = snowflake_schema.marts_schema.name
  roles         = [snowflake_role.analyst_role.name, snowflake_role.bi_reader_role.name]
  privilege     = "USAGE"
}

resource "snowflake_table_grant" "analyst_marts_select" {
  database_name = snowflake_database.finrisk_db.name
  schema_name   = snowflake_schema.marts_schema.name
  roles         = [snowflake_role.analyst_role.name]
  privilege     = "SELECT"
  all_tables    = true
}

resource "snowflake_view_grant" "bi_reader_views_select" {
  database_name = snowflake_database.finrisk_db.name
  schema_name   = snowflake_schema.marts_schema.name
  roles         = [snowflake_role.bi_reader_role.name]
  privilege     = "SELECT"
  all_views     = true
}