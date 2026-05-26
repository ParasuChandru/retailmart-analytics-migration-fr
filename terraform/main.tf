terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.85"
    }
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.30"
    }
  }

  backend "azurerm" {
    resource_group_name  = "rg-retailmart-terraform-state"
    storage_account_name = "rmterraformstate2024"
    container_name       = "tfstate"
    key                  = "retailmart-migration/terraform.tfstate"
  }
}

provider "azurerm" {
  features {}
}

provider "databricks" {
  alias          = "workspace"
  host           = var.workspace_url
  azure_workspace_resource_id = var.databricks_workspace_id
  azure_cli      = true
}

# ---------------------------------------------------------------------------
# Unity Catalog: Catalog
# ---------------------------------------------------------------------------
resource "databricks_catalog" "retailmart" {
  provider       = databricks.workspace
  name           = var.catalog_name
  comment        = "RetailMart Analytics Migration — Unity Catalog"
  isolation_mode = "ISOLATED"
  properties = {
    environment = var.environment
  }
}

# ---------------------------------------------------------------------------
# Schemas (layers)
# ---------------------------------------------------------------------------
resource "databricks_schema" "rm_bronze" {
  provider      = databricks.workspace
  name          = "rm_bronze_dr"
  catalog_name  = databricks_catalog.retailmart.name
  comment       = "Bronze layer — raw inbound events"
  properties = {
    layer = "bronze"
  }
}

resource "databricks_schema" "rm_silver" {
  provider      = databricks.workspace
  name          = "rm_silver_dr"
  catalog_name  = databricks_catalog.retailmart.name
  comment       = "Silver layer — cleansed, deduped data"
  properties = {
    layer = "silver"
  }
}

resource "databricks_schema" "rm_gold" {
  provider      = databricks.workspace
  name          = "rm_gold_dr"
  catalog_name  = databricks_catalog.retailmart.name
  comment       = "Gold layer — business-ready mart"
  properties = {
    layer = "gold"
  }
}

resource "databricks_schema" "rm_audit" {
  provider      = databricks.workspace
  name          = "rm_audit"
  catalog_name  = databricks_catalog.retailmart.name
  comment       = "Audit layer — run-level lineage tracking"
  properties = {
    layer = "audit"
  }
}

resource "databricks_schema" "rm_reference" {
  provider      = databricks.workspace
  name          = "rm_reference"
  catalog_name  = databricks_catalog.retailmart.name
  comment       = "Reference layer — static reference data"
  properties = {
    layer = "reference"
  }
}

# ---------------------------------------------------------------------------
# Unity Catalog: Grant read on catalog to analytics role
# ---------------------------------------------------------------------------
resource "databricks_grants" "catalog_grants" {
  provider      = databricks.workspace
  catalog       = databricks_catalog.retailmart.name

  grant {
    principal  = var.analytics_role_name
    privileges = ["USE_SCHEMA", "SELECT"]
  }

  grant {
    principal  = var.analytics_role_name
    privileges = ["CREATE_TABLE"]
    schema     = databricks_schema.rm_bronze.name
  }

  grant {
    principal  = var.analytics_role_name
    privileges = ["SELECT", "CREATE_VIEW"]
    schema     = databricks_schema.rm_silver.name
  }

  grant {
    principal  = var.analytics_role_name
    privileges = ["SELECT"]
    schema     = databricks_schema.rm_gold.name
  }

  grant {
    principal  = var.analytics_role_name
    privileges = ["SELECT"]
    schema     = databricks_schema.rm_audit.name
  }

  grant {
    principal  = var.analytics_role_name
    privileges = ["SELECT"]
    schema     = databricks_schema.rm_reference.name
  }
}
