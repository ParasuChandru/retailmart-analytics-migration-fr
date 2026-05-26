# ---------------------------------------------------------------------------
# Variables
# ---------------------------------------------------------------------------
variable "catalog_name" {
  description = "Unity Catalog catalog name"
  type        = string
  default     = "retailmart_migration_catalog"
}

variable "region" {
  description = "Azure region for resources"
  type        = string
  default     = "eastus2"
}

variable "workspace_url" {
  description = "Databricks workspace URL (e.g., https://adb-12345.azuredatabricks.net)"
  type        = string
}

variable "databricks_workspace_id" {
  description = "Azure Resource ID of the Databricks workspace"
  type        = string
}

variable "adls_container" {
  description = "ADLS Gen2 container name for retailmart data"
  type        = string
  default     = "retailmart-data"
}

variable "adls_account" {
  description = "ADLS Gen2 storage account name"
  type        = string
  default     = "stretailmartdata2024"
}

variable "environment" {
  description = "Deployment environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "analytics_role_name" {
  description = "AAD group name for analytics pipeline identity"
  type        = string
  default     = "retailmart-analytics-pipelines"
}

variable "markets" {
  description = "List of market codes to enable"
  type        = list(string)
  default     = ["GB", "DE", "FR"]
}

variable "fr_enabled" {
  description = "Whether FR territory override pipelines are enabled"
  type        = bool
  default     = true
}
