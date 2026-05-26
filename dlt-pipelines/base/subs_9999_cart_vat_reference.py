// ===========================================================================
# subs_9999_cart_vat_reference
# Layer: reference
# Catalog: retailmart_migration_catalog.rm_reference
# Pattern: Static reference table with market → VAT rate mapping
# ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import lit

# ---------------------------------------------------------------------------
# Reference data: market_code → VAT rates
# Updated via external process (CSV/JSON load from ADLS reference zone).
# Currently: GB 20%, DE 19%, FR 20% / 5.5% / 2.1% / 0% (handled in logic).
# ---------------------------------------------------------------------------

REFERENCE_DATA = [
    ("GB", 0.20, "STANDARD", "UK"),
    ("DE", 0.19, "STANDARD", "DE"),
    ("FR", 0.20, "STANDARD", "FR"),     # standard rate
    ("FR", 0.055, "REDUCED", "FR"),      # groceries, books
    ("FR", 0.021, "SUPER_REDUCED", "FR"), # medicines, newspapers
    ("FR", 0.00, "EXEMPT", "FR"),        # export, intra-EU reverse charge
]

ref_schema = "market_code STRING, vat_rate DOUBLE, vat_tier STRING, country_name STRING"

ref_df = spark.createDataFrame(REFERENCE_DATA, ref_schema)

@dlt.table(
    name="cart_vat_reference",
    table_properties={
        "pipelines.reset.allowed": "false",
    },
)
def cart_vat_reference():
    """
    VAT reference table — used by gold pipelines to look up rates.
    Territory overrides compute VAT in silver instead of gold.
    """
    dlt.merge(
        ref_df,
        target_table="retailmart_migration_catalog.rm_reference.cart_vat_reference",
        keys=["market_code", "vat_tier"],
        aligned=True,
    ).when_matched_update_all().when_not_matched_insert_all()

    return ref_df.select(
        col("market_code"),
        col("vat_rate"),
        col("vat_tier"),
        col("country_name"),
    )
