terraform {
  required_version = ">= 1.6.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    snowflake = {
      source  = "Snowflake-Labs/snowflake"
      version = "~> 0.92"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_s3_bucket" "finrisk_lakehouse" {
  bucket = "${var.project_prefix}-${var.env}-finrisk-lakehouse"
  tags = {
    Project     = "GovernedFinRiskPipeline"
    Environment = var.env
    DataClass   = "Restricted-PII-Governed"
  }
}

resource "aws_s3_bucket_public_access_block" "block_public" {
  bucket                  = aws_s3_bucket.finrisk_lakehouse.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "snowflake_warehouse" "transform_wh" {
  name                = "FINRISK_TRANSFORM_WH"
  warehouse_size      = "XSMALL"
  auto_suspend        = 60
  auto_resume         = true
  initially_suspended = true
}

resource "snowflake_role" "dbt_transformer" {
  name = "FINRISK_DBT_TRANSFORMER_ROLE"
}

resource "snowflake_role" "bi_analyst" {
  name = "FINRISK_BI_ANALYST_ROLE"
}
