variable "aws_region" {
  description = "AWS region for S3 data lake buckets and IAM resources"
  type        = string
  default     = "ap-southeast-1"
}

variable "project_prefix" {
  description = "Prefix applied across cloud and warehouse resources"
  type        = string
  default     = "finrisk"
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "raw_bucket_name" {
  description = "S3 bucket name for raw ingested Parquet/JSON payloads"
  type        = string
}

variable "curated_bucket_name" {
  description = "S3 bucket name for curated and quarantined data artifacts"
  type        = string
}

variable "transform_warehouse_size" {
  description = "Snowflake warehouse size for transformation workloads"
  type        = string
  default     = "X-SMALL"
}

variable "analytics_warehouse_size" {
  description = "Snowflake warehouse size for analyst and BI workloads"
  type        = string
  default     = "X-SMALL"
}