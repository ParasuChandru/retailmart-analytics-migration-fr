// ===========================================================================
// subs_9990_audit_log
# Layer: audit
# Pattern: Captures every pipeline run, row counts, and lineage metadata
# Catalog: retailmart_migration_catalog.rm_audit
# ---------------------------------------------------------------------------

import dlt
from pyspark.sql.functions import col, current_timestamp, lit, input_file_name

# ---------------------------------------------------------------------------
# Read from gold to capture audit metadata
# ---------------------------------------------------------------------------
gold_table = dlt.read("subs_0120_cart_events_si_transformed_to_gold")

@gold_table(name="subs_9990_audit_log")
def audit_capture():
    """
    Audit table — one row per pipeline run per market.
    Tracks row counts, sources, and run metadata.
    """
    audit_meta = (
        gold_table
        .groupBy(col("market_code"))
        .agg(
            lit("${dlt.run_id}").alias("run_id"),
            current_timestamp().alias("run_timestamp"),
            lit("retailmart_cart_service").alias("source_system"),
            count("*").alias("row_count"),
            countDistinct("cart_id").alias("distinct_carts"),
            countDistinct("user_id").alias("distinct_users"),
            min("event_timestamp").alias("min_event_ts"),
            max("event_timestamp").alias("max_event_ts"),
            input_file_name().alias("source_file_pattern"),
        )
        .select(
            col("run_id"),
            col("run_timestamp"),
            col("source_system"),
            col("market_code"),
            col("row_count"),
            col("distinct_carts"),
            col("distinct_users"),
            col("min_event_ts"),
            col("max_event_ts"),
            col("source_file_pattern"),
            current_timestamp().alias("audit_ingest_ts"),
        )
    )

    dlt.merge(
        audit_meta,
        target_table="retailmart_migration_catalog.rm_audit.pipeline_audit_log",
        keys=["run_id", "market_code"],
        aligned=True,
    ).when_matched_update_all().when_not_matched_insert_all()

    return audit_meta
