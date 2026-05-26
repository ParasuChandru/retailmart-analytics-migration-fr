// ===========================================================================
// subs_0100_cart_events_br_to_si_fr_override
// Layer: bronze → silver  (FR territory override)
// Pattern: Append + Dedupe  — same base logic, modified filters
//
// Overrides vs base:
//   1. Cart-origin filter:  include WEB, MOBILE_APP, and MARKETPLACE_FR only
//      (exclude IN_STORE for FR)
//   2. Recurrence: streaming
//      (base GB/DE may use batch — FR streaming preferred due to volume)
//   3. VAT flag pre-computed from FR reference table
# ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import col, current_timestamp, lit

# ---------------------------------------------------------------------------
# Bronze source
# ---------------------------------------------------------------------------
bronze_raw = (
    dlt.read("bronze_cart_events_source")
    .withColumn("ingest_ts", col("event_ts").cast("timestamp"))
    .withColumn("source_system", lit("retailmart_cart_service"))
)

# ---------------------------------------------------------------------------
# FR-specific filter: only FR market_code
# ---------------------------------------------------------------------------
fr_bronze = bronze_raw.filter(col("market_code") == "FR")

# ---------------------------------------------------------------------------
# Cart-origin filter (FR-specific): WEB, MOBILE_APP, MARKETPLACE_FR
# ---------------------------------------------------------------------------
fr_origin_filter = col("cart_origin").isin(["WEB", "MOBILE_APP", "MARKETPLACE_FR"])
fr_bronze = fr_bronze.filter(fr_origin_filter)

# ---------------------------------------------------------------------------
# DEDUPE — same natural key
# ---------------------------------------------------------------------------
@streaming_table(name="subs_0100_cart_events_br_to_si_fr_override")
def cart_events_bronze_to_silver_fr():
    deduped = (
        fr_bronze
        .withColumn(
            "row_rn",
            col("row_number").over(
                partitionBy=["cart_id", "line_id", "market_code"]
                .orderBy(col("event_ts").desc())
            )
        )
        .filter(col("row_rn") == 1)
        .drop("row_rn")
    )

    # MERGE into silver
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
        col("event_ts").alias("event_timestamp"),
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
