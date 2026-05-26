# Data Lineage & Mapping Document

**Programme**: RetailMart Analytics Migration
**Version**: 1.0 (FR Territory Extension)
**Date**: 2026-05-26

## 1. Architecture Overview

```
┌─────────────────────┐
│  Cart Event Source  │  (Kafka / Event Hub / ADLS JSON)
│  cart_id, line_id,  │
│  user_id, product,  │
│  quantity, price,   │
│  market_code,       │
│  event_type,        │
│  cart_origin,       │
│  event_ts           │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────────────────────────────────────┐
│  BRONZE Layer                                        │
│  catalog: retailmart_migration_catalog               │
│  schema:  rm_bronze_dr                               │
│  Pipeline: subs_0100_cart_events_br_to_si_base       │
│  Pipeline: subs_0100_cart_events_br_to_si_fr_override│
│                                                      │
│  Columns: cart_id, line_id, market_code,             │
│           user_id, session_id, product_id,           │
│           product_name, quantity, unit_price,        │
│           currency, event_type, cart_origin,         │
│           cart_status, event_ts → event_timestamp,   │
│           ingest_ts, source_system                   │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│  SILVER Layer                                        │
│  catalog: retailmart_migration_catalog               │
│  schema:  rm_silver_dr                               │
│  Pipeline: subs_0110_cart_events_si_to_si_transformed│
│  Pipeline: subs_0110_cart_events_si_to_si_transformed│
│             _fr                                      │
│                                                      │
│  Columns: (all bronze +)                              │
│           line_total, is_high_value, is_grocery,     │
│           event_category, (FR: applied_vat_rate,     │
│           vat_amount, line_total_incl_vat,           │
│           fr_tax_flag)                                │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│  GOLD Layer                                          │
│  catalog: retailmart_migration_catalog               │
│  schema:  rm_gold_dr                                 │
│  Pipeline: subs_0120_cart_events_si_transformed_to_  │
│             gold                                     │
│  Pipeline: subs_0120_cart_events_si_transformed_to_  │
│             gold_fr                                  │
│                                                      │
│  Columns: (all silver +)                              │
│           line_total_excl_vat, applied_vat_rate,     │
│           vat_amount, line_total_incl_vat,           │
│           (FR: fr_tax_flag), gold_processed_ts       │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│  AUDIT Layer                                         │
│  catalog: retailmart_migration_catalog               │
│  schema:  rm_audit                                   │
│  Pipeline: subs_9990_audit_log                       │
│                                                      │
│  Columns: run_id, run_timestamp, source_system,      │
│           market_code, row_count, distinct_carts,    │
│           distinct_users, min_event_ts, max_event_ts,│
│           source_file_pattern, audit_ingest_ts       │
└────────────────┬────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────┐
│  REFERENCE Layer                                     │
│  catalog: retailmart_migration_catalog               │
│  schema:  rm_reference                               │
│  Table: cart_vat_reference                           │
│                                                      │
│  Columns: market_code, vat_rate, vat_tier,           │
│           country_name                               │
└─────────────────────────────────────────────────────┘
```

## 2. Pipeline Data Flow

### Base Pipelines (GB, DE)

```
bronze_raw  ──[subs_0100]──→  silver (deduped)
                                    │
                              [subs_0110]──→  silver (enriched)
                                                    │
                                              [subs_0120]──→  gold (VAT merged)
```

### FR Override Pipelines

```
bronze_raw  ──[subs_0100_fr]──→  silver (deduped, FR-filtered)
                                         │
                                   [subs_0110_fr]──→  silver (FR VAT computed)
                                                         │
                                                   [subs_0120_fr]──→  gold (FR)
```

### Shared Resources

```
bronze  ──[subs_0110]──────────→  silver  ──[subs_9990_audit]──→  audit
bronze  ──[subs_9999_vat_ref]──→  reference
```

## 3. Column Mapping

### Bronze → Silver (all pipelines)

| Bronze Column | Silver Column | Transform |
|--------------|---------------|-----------|
| `event_ts` | `event_timestamp` | CAST to timestamp |
| `(new)` | `ingest_ts` | `current_timestamp()` |
| `(new)` | `source_system` | Literal: `"retailmart_cart_service"` |
| `market_code` | `market_code` | Pass-through |

### Silver → Silver Transform (subs_0110)

| Source | Derived Column | Logic |
|--------|---------------|-------|
| `unit_price * quantity` | `line_total` | ROUND(..., 2) |
| `line_total >= 200` (GB/DE) / `>= 150` (FR) | `is_high_value` | Boolean |
| `product_category = 'GROCERY'` | `is_grocery` | Boolean |
| `event_type` | `event_category` | CASE mapping |

### Silver → Gold (subs_0120)

| Source | Derived Column | Logic |
|--------|---------------|-------|
| `line_total` | `line_total_excl_vat` | Pass-through |
| ref.vat_rate | `applied_vat_rate` | JOIN on market_code |
| `line_total * vat_rate` | `vat_amount` | ROUND(..., 2) |
| `line_total * (1 + vat_rate)` | `line_total_incl_vat` | ROUND(..., 2) |
| `(new)` | `gold_processed_ts` | `current_timestamp()` |

## 4. MERGE Keys

| Layer Transition | MERGE / Dedupe Key | Strategy |
|-----------------|-------------------|----------|
| Bronze → Silver | `(cart_id, line_id, market_code)` | Upsert on latest event_ts |
| Silver → Gold | `(cart_id, line_id, market_code)` | Upsert on gold_processed_ts |

## 5. File Storage Mapping

| Layer | ADLS Path |
|-------|-----------|
| Bronze source | `abfss://retailmart-data@stretailmartdata2024.dfs.core.windows.net/delta/bronze/cart_events/` |
| Silver | `abfss://retailmart-data@stretailmartdata2024.dfs.core.windows.net/delta/silver/cart_events/` |
| Gold | `abfss://retailmart-data@stretailmartdata2024.dfs.core.windows.net/delta/gold/cart_events/` |
| DLT State | `abfss://retailmart-data@stretailmartdata2024.dfs.core.windows.net/delta/state/{pipeline}/` |
