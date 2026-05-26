// ===========================================================================
// subs_0120_cart_events_si_transformed_to_gold_fr
// Layer: silver → gold  (FR territory override)
# Pattern: MERGE (upsert) into gold mart
# Natural key for MERGE: (cart_id, line_id, market_code)
#
# Overrides vs base:
#   1. Source table: reads FR-transformed silver (subs_0110_fr)
#   2. VAT/tax: already computed in silver_fr — use directly, no re-join needed
#   3. MERGE target: same gold schema, partitioned by market_code
# ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import col, current_timestamp, lit

# ---------------------------------------------------------------------------
# Read from FR transformed silver
# ---------------------------------------------------------------------------
silver_fr_transformed = dlt.read("subs_0110_cart_events_si_to_si_transformed_fr")

@gold_table(name="subs_0120_cart_events_si_transformed_to_gold_fr")
def cart_events_to_gold_fr():
    gold_records = silver_fr_transformed.select(
        col("cart_id"),
        col("line_id"),
        col("market_code"),
        col("event_timestamp"),
        col("user_id"),
        col("session_id"),
        col("product_id"),
        col("product_name"),
        col("product_category"),
        col("quantity"),
        col("unit_price"),
        col("line_total").alias("line_total_excl_vat"),
        col("applied_vat_rate"),
        col("vat_amount"),
        col("line_total_incl_vat"),
        col("currency"),
        col("event_type"),
        col("event_category"),
        col("cart_origin"),
        col("cart_status"),
        col("is_high_value"),
        col("is_grocery"),
        col("fr_tax_flag"),
        col("ingest_ts"),
        col("source_system"),
        current_timestamp().alias("gold_processed_ts"),
    )

    # MERGE into gold mart — partitioned by market_code = 'FR'
    dlt.merge(
        gold_records,
        target_table="retailmart_migration_catalog.rm_gold_dr.cart_events_gold",
        keys=["cart_id", "line_id", "market_code"],
        aligned=True,
    ).when_matched_update_all(
        condition="target.gold_processed_ts < source.gold_processed_ts",
    ).when_not_matched_insert_all()

    return gold_records.select(
        col("cart_id"),
        col("line_id"),
        col("market_code"),
        col("event_timestamp"),
        col("user_id"),
        col("session_id"),
        col("product_id"),
        col("product_name"),
        col("product_category"),
        col("quantity"),
        col("unit_price"),
        col("line_total_excl_vat"),
        col("applied_vat_rate"),
        col("vat_amount"),
        col("line_total_incl_vat"),
        col("currency"),
        col("event_type"),
        col("event_category"),
        col("cart_origin"),
        col("cart_status"),
        col("is_high_value"),
        col("is_grocery"),
        col("fr_tax_flag"),
        col("ingest_ts"),
        col("source_system"),
        col("gold_processed_ts"),
    )
