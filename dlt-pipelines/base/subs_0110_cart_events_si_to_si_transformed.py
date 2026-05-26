// ===========================================================================
// subs_0110_cart_events_si_to_si_transformed
// Layer: silver → silver (business rules)
// Pattern: Enrich with derived columns, apply business rules
// Markets: GB, DE (live); extended to FR via territory override
// ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import (
    col, round as spark_round, when, lit, coalesce,
)

# ---------------------------------------------------------------------------
# Read from silver
# ---------------------------------------------------------------------------
silver_raw = dlt.read("subs_0100_cart_events_br_to_si_base")

# ---------------------------------------------------------------------------
# Business rules — COMMON (applies to GB, DE, and will apply to FR)
# ---------------------------------------------------------------------------

@transforming_table(
    name="subs_0110_cart_events_si_to_si_transformed",
    input="subs_0100_cart_events_br_to_si_base",
)
def cart_events_silver_transform():
    enriched = silver_raw.withColumn(
        "line_total",
        spark_round(col("unit_price") * col("quantity"), 2),
    ).withColumn(
        "is_high_value",
        col("line_total") >= 200.00,
    ).withColumn(
        "is_grocery",
        col("product_category") == "GROCERY",  # enriched from ref data
    ).withColumn(
        "event_category",
        when(col("event_type") == "ADD")      .then("ADDITION")
        .when(col("event_type") == "REMOVE")   .then("REMOVAL")
        .when(col("event_type") == "UPDATE")   .then("MODIFICATION")
        .when(col("event_type") == "CHECKOUT") .then("PURCHASE")
        .otherwise("OTHER"),
    )

    return enriched.select(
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
        col("line_total"),
        col("currency"),
        col("event_type"),
        col("event_category"),
        col("cart_origin"),
        col("cart_status"),
        col("is_high_value"),
        col("is_grocery"),
        col("ingest_ts"),
        col("source_system"),
    )
