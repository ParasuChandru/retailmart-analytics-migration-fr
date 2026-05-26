// ===========================================================================
// subs_0100_cart_events_br_to_si_base
// Layer: bronze → silver
// Pattern: Append + Dedupe
// Markets: GB (UK), DE (live); extended to FR in territory override
// Natural key for dedupe: (cart_id, line_id, market_code)
// ===========================================================================

import dlt
from pyspark.sql.functions import col, current_timestamp, lit, coalesce

# ---------------------------------------------------------------------------
# Bronze source: raw cart event JSON/stream
# Location: adls://<container>/retailmart/bronze/cart_events/
# ---------------------------------------------------------------------------
bronze_raw = (
    dlt.read("bronze_cart_events_source")
    .withColumn("ingest_ts", col("event_ts").cast("timestamp"))
    .withColumn("source_system", lit("retailmart_cart_service"))
)

# ---------------------------------------------------------------------------
# DEDUPE — keep latest event per (cart_id, line_id, market_code)
# Source system provides a sequence_number or event_ts for tie-breaking.
# ---------------------------------------------------------------------------
@streaming_table(name="subs_0100_cart_events_br_to_si_base")
def cart_events_bronze_to_silver_base():
    deduped = (
        bronze_raw
        .withColumn(
            "row_rn",
            col("row_number").over(
                partitionBy=["cart_id", "line_id", "market_code"]
                .orderBy(col("event_ts").desc())
            )
        )
        .filter(col("row_rn") == 1)
        .drop("row_rn")
        .select(
            col("cart_id"),
            col("line_id"),
            col("market_code"),
            col("event_ts").alias("event_timestamp"),
            col("user_id"),
            col("session_id"),
            col("product_id"),
            col("product_name"),
            col("quantity"),
            col("unit_price"),
            col("currency"),
            col("event_type"),       # ADD, REMOVE, UPDATE, CHECKOUT
            col("cart_origin"),       # WEB, MOBILE_APP, IN_STORE, PARTNER
            col("cart_status"),       # ACTIVE, ABANDONED, COMPLETED
            col("ingest_ts"),
            col("source_system"),
            col("market_code"),       # audit column
        )
    )

    # Merge into silver: upsert (MERGE) on natural key
    dlt.merge(
        deduped,
        target_table="retailmart_migration_catalog.rm_silver_dr.cart_events_silver",
        keys=["cart_id", "line_id", "market_code"],
        aligned=True,
    ).when_matched_update_all(
        condition="target.event_ts < source.event_ts",
    ).when_not_matched_insert_all()

    return deduped.select(
        col("cart_id"),
        col("line_id"),
        col("market_code"),
        col("event_timestamp"),
        col("user_id"),
        col("session_id"),
        col("product_id"),
        col("product_name"),
        col("quantity"),
        col("unit_price"),
        col("currency"),
        col("event_type"),
        col("cart_origin"),
        col("cart_status"),
        col("ingest_ts"),
        col("source_system"),
    )
