// ===========================================================================
// subs_0120_cart_events_si_transformed_to_gold
// Layer: silver → gold
// Pattern: MERGE (upsert) into gold mart
// Natural key for MERGE: (cart_id, line_id, market_code)
// Markets: GB, DE (live); extended to FR via territory override
# ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import col, round as spark_round, current_timestamp, lit

# ---------------------------------------------------------------------------
# Read from transformed silver
# ---------------------------------------------------------------------------
silver_transformed = dlt.read("subs_0110_cart_events_si_to_si_transformed")

# ---------------------------------------------------------------------------
# Gold table — aggregated per cart event line at the gold level
# Includes VAT/tax computation common to all markets (market-specific
# rates are handled in the territory override via the reference layer).
# ---------------------------------------------------------------------------
@gold_table(name="subs_0120_cart_events_si_transformed_to_gold")
def cart_events_to_gold():
    # Join with reference data for VAT rate look-up
    vat_ref = dlt.read("cart_vat_reference")

    joined = silver_transformed.alias("s").join(
        vat_ref.alias("v"),
        on=(col("s.market_code") == col("v.market_code")),
        how="left",
    )

    gold_records = joined.select(
        col("s.cart_id"),
        col("s.line_id"),
        col("s.market_code"),
        col("s.event_timestamp"),
        col("s.user_id"),
        col("s.session_id"),
        col("s.product_id"),
        col("s.product_name"),
        col("s.product_category"),
        col("s.quantity"),
        col("s.unit_price"),
        col("s.line_total").alias("line_total_excl_vat"),
        col("v.vat_rate").alias("applied_vat_rate"),
        spark_round(col("s.line_total") * col("v.vat_rate"), 2).alias("vat_amount"),
        spark_round(col("s.line_total") * (1 + col("v.vat_rate")), 2).alias("line_total_incl_vat"),
        col("s.currency"),
        col("s.event_type"),
        col("s.event_category"),
        col("s.cart_origin"),
        col("s.cart_status"),
        col("s.is_high_value"),
        col("s.is_grocery"),
        col("s.ingest_ts"),
        col("s.source_system"),
        current_timestamp().alias("gold_processed_ts"),
    )

    # MERGE into gold mart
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
        col("ingest_ts"),
        col("source_system"),
        col("gold_processed_ts"),
    )
