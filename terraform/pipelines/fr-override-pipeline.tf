# ---------------------------------------------------------------------------
# FR Territory Override DLT Pipelines — Terraform resources
# Market: FR (France)
# ---------------------------------------------------------------------------

resource "databricks_pipeline" "subs_0100_br_to_si_fr" {
  name            = "subs_0100_cart_events_br_to_si_fr_override"
  resource_family = "retailmart-fr"
  catalog         = var.catalog_name
  storage         = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/state/subs_0100_fr/"
  configuration = {
    "br.source.path" = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/bronze/cart_events/"
    "br.target.schema" = var.catalog_name
    "br.target.table"  = "rm_silver_dr.cart_events_silver"
    "br.fr.filter"     = "true"
    "br.fr.origin.include" = "WEB,MOBILE_APP,MARKETPLACE_FR"
  }

  library {
    python {
      file = "dlt-pipelines/fr-override/subs_0100_cart_events_br_to_si_fr_override.py"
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
      market        = "FR"
    }
  }

  trigger {
    frequency = 60             # streaming: every 1 min
    max_backlog_files = 5000
  }
}

# ---------------------------------------------------------------------------
# subs_0110 FR silver transformation
# ---------------------------------------------------------------------------
resource "databricks_pipeline" "subs_0110_si_transformed_fr" {
  name            = "subs_0110_cart_events_si_to_si_transformed_fr"
  resource_family = "retailmart-fr"
  catalog         = var.catalog_name
  storage         = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/state/subs_0110_fr/"

  library {
    python {
      file = "dlt-pipelines/fr-override/subs_0110_cart_events_si_to_si_transformed_fr.py"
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
      market        = "FR"
    }
  }

  depends_on = [
    databricks_pipeline.subs_0100_br_to_si_fr
  ]
}

# ---------------------------------------------------------------------------
# subs_0120 FR gold MERGE
# ---------------------------------------------------------------------------
resource "databricks_pipeline" "subs_0120_si_to_gold_fr" {
  name            = "subs_0120_cart_events_si_transformed_to_gold_fr"
  resource_family = "retailmart-fr"
  catalog         = var.catalog_name
  storage         = "abfss://${var.adls_container}@${var.adls_account}.dfs.core.windows.net/delta/state/subs_0120_fr/"

  library {
    python {
      file = "dlt-pipelines/fr-override/subs_0120_cart_events_si_transformed_to_gold_fr.py"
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
      market        = "FR"
    }
  }

  depends_on = [
    databricks_pipeline.subs_0110_si_transformed_fr
  ]
}

# ---------------------------------------------------------------------------
# Conditional enable/disable for FR (feature-flagged)
# ---------------------------------------------------------------------------
# Add count = var.fr_enabled to each resource if a feature-flag toggle is desired.
