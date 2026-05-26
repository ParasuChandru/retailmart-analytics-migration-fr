// ===========================================================================
// subs_0110_cart_events_si_to_si_transformed_fr
// Layer: silver → silver  (FR territory override)
// Pattern: Business-rule transform — FR-specific VAT, tax flags, recurrence
#
# Overrides vs base:
#   1. VAT/tax flags:
#      - Standard VAT rate: 20.0%  (French standard rate)
#      - Reduced VAT rate: 5.5%   (appliable to groceries, books)
#      - Super-reduced VAT rate: 2.1%  (appliable to medicines, newspapers)
#      - VAT exemption flag: true for export / intra-EU reverse charge
#   2. Recurrence: streaming (continous processing)
#   3. Cart-origin filter: same as FR bronze override (WEB, MOBILE_APP, MARKETPLACE_FR)
#   4. High-value threshold for FR: €150 (lower than GB/DE €200)
# ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import col, round as spark_round, when, lit

# ---------------------------------------------------------------------------
# Read from FR silver (or shared silver)
# ---------------------------------------------------------------------------
silver_fr = dlt.read("subs_0100_cart_events_br_to_si_fr_override")

@transforming_table(
    name="subs_0110_cart_events_si_to_si_transformed_fr",
    input="subs_0100_cart_events_br_to_si_fr_override",
)
def cart_events_silver_transform_fr():
    # FR VAT rate assignment based on product category
    vat_rate_expr = when(
        col("product_category") == "PHARMACY"
    ).then(0.021).when(
        col("product_category") == "GROCERY"
    ).then(0.055).when(
        col("product_category") == "BOOK"
    ).then(0.055).when(
        col("is_export_eligible") == True
    ).then(0.0).otherwise(0.20)

    # FR high-value threshold: €150
    enriched = silver_fr.withColumn(
        "line_total",
        spark_round(col("unit_price") * col("quantity"), 2),
    ).withColumn(
        "applied_vat_rate",
        vat_rate_expr,
    ).withColumn(
        "vat_amount",
        spark_round(col("line_total") * col("applied_vat_rate"), 2),
    ).withColumn(
        "line_total_incl_vat",
        spark_round(col("line_total") * (1 + col("applied_vat_rate")), 2),
    ).withColumn(
        "is_high_value",
        col("line_total") >= 150.00,       # FR threshold
    ).withColumn(
        "is_grocery",
        col("product_category") == "GROCERY",
    ).withColumn(
        "event_category",
        when(col("event_type") == "ADD")      .then("ADDITION")
        .when(col("event_type") == "REMOVE")   .then("REMOVAL")
        .when(col("event_type") == "UPDATE")   .then("MODIFICATION")
        .when(col("event_type") == "CHECKOUT") .then("PURCHASE")
        .otherwise("OTHER"),
    ).withColumn(
        "fr_tax_flag",
        when(vat_rate_expr == 0.0)      .then("EXEMPT")
        .when(vat_rate_expr == 0.021)   .then("SUPER_REDUCED")
        .when(vat_rate_expr == 0.055)   .then("REDUCED")
        .when(vat_rate_expr == 0.20)    .then("STANDARD")
        .otherwise("UNKNOWN"),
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
    )
