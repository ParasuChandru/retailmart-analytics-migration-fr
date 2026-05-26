output "catalog_name" {
  value       = databricks_catalog.retailmart.name
  description = "Unity Catalog catalog name"
}

output "schemas" {
  value = {
    bronze   = databricks_schema.rm_bronze.name
    silver   = databricks_schema.rm_silver.name
    gold     = databricks_schema.rm_gold.name
    audit    = databricks_schema.rm_audit.name
    reference = databricks_schema.rm_reference.name
  }
  description = "Layer schema names"
}

output "full_catalog_path" {
  value       = databricks_catalog.retailmart.name
  description = "Full catalog path for DLT references"
}
