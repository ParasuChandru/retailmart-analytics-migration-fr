# Terraform — RetailMart Analytics Migration

## Structure

```
terraform/
├── main.tf                    # Root: providers, backend
├── variables.tf               # Input variables
├── outputs.tf                 # Outputs
├── modules/
│   └── unity-catalog/
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
├── dlt/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── pipelines/
│   ├── base-pipeline.tf
│   └── fr-override-pipeline.tf
└── states/
    ├── terraform.tfstate.d/
    │   └── dev/
    ├── terraform.tfstate.d/
    │   └── staging/
    └── terraform.tfstate.d/
        └── prod/
```

## Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `catalog_name` | string | `retailmart_migration_catalog` | Unity Catalog catalog name |
| `region` | string | `eastus2` | Azure region |
| `workspace_url` | string | — | Databricks workspace URL |
| `adls_container` | string | `retailmart-data` | ADLS Gen2 container |
| `environment` | string | `dev` | Deployment environment |
