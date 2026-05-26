# ---------------------------------------------------------------------------
# Base DLT Pipelines — Terraform resources
# Markets: GB, DE (live)
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# subs_0100_cart_events_br_to_si_base  (bronze → silver)
# ---------------------------------------------------------------------------
resource "databricks_pipeline" "subs_0100_br_to_si_base" {
  name            = "subs_0100_cart_events_br_to_si_base"
  resource_family = "retailmart-base"
  catalog         = var.catalog_name
  storage         = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/state/subs_0100/"
  configuration = {
    "br.source.path" = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/bronze/cart_events/"
    "br.target.schema" = var.catalog_name
    "br.target.table"  = "rm_silver_dr.cart_events_silver"
  }

  library {
    python {
      file = "dlt-pipelines/base/subs_0100_cart_events_br_to_si_base.py"
    }
  }

  channel       = "CURRENT"
  photon        = true
  distribution  = "standard"

  cluster {
    label = "default"
    num_workers = 3
    node_type_id = "Standard_DS3_v2"
    custom_tags {
      ResourceClass = "PoolScoped"
    }
  }

  trigger {
    frequency = 300            # every 5 min
    max_backlog_files = 10000
  }
}

# ---------------------------------------------------------------------------
# subs_0110_cart_events_si_to_si_transformed  (silver → silver)
# ---------------------------------------------------------------------------
resource "databricks_pipeline" "subs_0110_si_transformed_base" {
  name            = "subs_0110_cart_events_si_to_si_transformed"
  resource_family = "retailmart-base"
  catalog         = var.catalog_name
  storage         = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/state/subs_0110/"

  library {
    python {
      file = "dlt-pipelines/base/subs_0110_cart_events_si_to_si_transformed.py"
    }
  }

  channel       = "CURRENT"
  photon        = true
  distribution  = "standard"

  cluster {
    label = "default"
    num_workers = 3
    node_type_id = "Standard_DS3_v2"
    custom_tags {
      ResourceClass = "PoolScoped"
    }
  }

  depends_on = [
    databricks_pipeline.subs_0100_br_to_si_base
  ]
}

# ---------------------------------------------------------------------------
# subs_0120_cart_events_si_transformed_to_gold  (silver → gold)
# ---------------------------------------------------------------------------
resource "databricks_pipeline" "subs_0120_si_to_gold_base" {
  name            = "subs_0120_cart_events_si_transformed_to_gold"
  resource_family = "retailmart-base"
  catalog         = var.catalog_name
  storage         = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/state/subs_0120/"

  library {
    python {
      file = "dlt-pipelines/base/subs_0120_cart_events_si_transformed_to_gold.py"
    }
  }

  channel       = "CURRENT"
  photon        = true
  distribution  = "standard"

  cluster {
    label = "default"
    num_workers = 5
    node_type_id = "Standard_DS4_v2"
    custom_tags {
      ResourceClass = "PoolScoped"
    }
  }

  depends_on = [
    databricks_pipeline.subs_0110_si_transformed_base
  ]
}
