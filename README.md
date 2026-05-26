# RetailMart Analytics Migration — FR Territory Extension

## Overview

This repository contains the Delta Live Tables (DLT) pipelines, Terraform IaC, and
documentation for extending the **RetailMart Analytics Migration** program to include
the **France (FR)** market alongside the already-live UK (GB) and DE markets.

## Platform

- **Compute**: Azure Databricks
- **Catalog**: Unity Catalog — `retailmart_migration_catalog`
- **Storage**: Delta on ADLS Gen2

## Catalog & Schemas

| Layer       | Schema                          | Description                         |
|-------------|---------------------------------|-------------------------------------|
| **bronze**  | `retailmart_migration_catalog.rm_bronze_dr`      | Raw inbound events (cart events)   |
| **silver**  | `retailmart_migration_catalog.rm_silver_dr`      | Cleansed, deduped, schema-enforced |
| **gold**    | `retailmart_migration_catalog.rm_gold_dr`        | Business-merged, mart-ready        |
| **audit**   | `retailmart_migration_catalog.rm_audit`           | Run-level audit & lineage table    |
| **reference**| `retailmart_migration_catalog.rm_reference`      | Static reference data (markets, VAT)|

## Approved Base Pipelines (in production — GB, DE)

| Pipeline | Layer Transition | Pattern |
|----------|-----------------|---------|
| `subs_0100_cart_events_br_to_si_base` | bronze → silver | Append + dedupe |
| `subs_0110_cart_events_si_to_si_transformed` | silver → silver | Business-rule transform |
| `subs_0120_cart_events_si_transformed_to_gold` | silver → gold | MERGE (upsert) |

## FR Territory Override Pipelines

| Pipeline | Layer Transition | Notes |
|----------|-----------------|-------|
| `subs_0100_cart_events_br_to_si_fr_override` | bronze → silver | FR-specific recurrence, cart-origin filters |
| `subs_0110_cart_events_si_to_si_transformed_fr` | silver → silver | FR VAT/tax flags, local business rules |
| `subs_0120_cart_events_si_transformed_to_gold_fr` | silver → gold | MERGE on `(cart_id, line_id, market_code)` |

## Natural Key (silver & gold MERGE)

```
(cart_id, line_id, market_code)
```

## Audit Columns (all layers)

- `run_id` — pipeline run identifier (UUID)
- `ingest_ts` — ingestion timestamp (UTC)
- `source_system` — origin system identifier
- `market_code` — ISO 2-letter country code (`GB`, `DE`, `FR`)

## Quick Links

- [Data Lineage & Mapping](docs/lineage/DATA-LINEAGE-MAPPING.md)
- [FR Market Rules](docs/market-rules/FR-MARKET-RULES.md)
- [User Stories](docs/USER-STORIES.md)
- [Test Cases](docs/TEST-CASES.md)
