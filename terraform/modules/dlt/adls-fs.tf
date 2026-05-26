# ---------------------------------------------------------------------------
# ADLS Gen2 — Folder structure & ACLs for retailmart
# ---------------------------------------------------------------------------

# Storage account (referenced by existing resource, or create new)
# resource "azurerm_storage_account" "retailmart" { ... }

resource "azurerm_storage_container" "retailmart_data" {
  name                  = var.adls_container
  storage_account_name  = var.adls_account
  container_access_type = "private"
}

# ---------------------------------------------------------------------------
# Bronze folder
# ---------------------------------------------------------------------------
resource "azurerm_storage_blob" "bronze_prefix" {
  name                   = "delta/bronze/cart_events/"
  storage_account_name   = var.adls_account
  storage_container_name = var.adls_container
  type                   = "Block"
  source_content         = ""
}

# ---------------------------------------------------------------------------
# Silver folder
# ---------------------------------------------------------------------------
resource "azurerm_storage_blob" "silver_prefix" {
  name                   = "delta/silver/cart_events/"
  storage_account_name   = var.adls_account
  storage_container_name = var.adls_container
  type                   = "Block"
  source_content         = ""
}

# ---------------------------------------------------------------------------
# Gold folder
# ---------------------------------------------------------------------------
resource "azurerm_storage_blob" "gold_prefix" {
  name                   = "delta/gold/cart_events/"
  storage_account_name   = var.adls_account
  storage_container_name = var.adls_container
  type                   = "Block"
  source_content         = ""
}

# ---------------------------------------------------------------------------
# State folder (DLT checkpoint storage)
# ---------------------------------------------------------------------------
resource "azurerm_storage_blob" "state_prefix" {
  name                   = "delta/state/"
  storage_account_name   = var.adls_account
  storage_container_name = var.adls_container
  type                   = "Block"
  source_content         = ""
}

# ---------------------------------------------------------------------------
# ACL: Grant analytics role read/write on data paths
# ---------------------------------------------------------------------------
# ACL grants are done via Azure RBAC + ADLS ACLs:
#
# 1. rbac: retailmart-analytics-pipelines → Storage Blob Data Contributor
# 2. ACL: recursive grant on /delta/bronze, /delta/silver, /delta/gold
#
# Example Azure CLI for ACL grants (run outside Terraform):
#
#   az storage fs directory-permissions update \
#     --account-name "${var.adls_account}" \
#     --file-system "${var.adls_container}" \
#     --path "delta/bronze" \
#     --acl "uid:analytics-pipeline:rwx,group::r-x,other::---"
#
#   az storage fs directory-permissions update \
#     --account-name "${var.adls_account}" \
#     --file-system "${var.adls_container}" \
#     --path "delta/silver" \
#     --acl "uid:analytics-pipeline:rwx,group::r-x,other::---"
#
#   az storage fs directory-permissions update \
#     --account-name "${var.adls_account}" \
#     --file-system "${var.adls_container}" \
#     --path "delta/gold" \
#     --acl "uid:analytics-pipeline:r-x,group::r-x,other::---"
