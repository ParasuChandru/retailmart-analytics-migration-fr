# User Stories — RetailMart Analytics Migration (FR Territory Extension)

## Summary

| # | Title | Priority | Points |
|---|-------|----------|--------|
| US-01 | Ingest FR cart events into bronze → silver (deduped) | Must | 5 |
| US-02 | Transform FR silver with FR-specific VAT and tax logic | Must | 8 |
| US-03 | MERGE FR silver → gold with correct VAT computation | Must | 5 |
| US-04 | Deploy Unity Catalog schemas and pipeline IaC for FR | Must | 3 |
| US-05 | Capture audit lineage for FR pipeline runs | Should | 3 |
| US-06 | Validate FR VAT rates against reference data | Should | 3 |
| US-07 | Configure ADLS Gen2 ACLs for FR data paths | Should | 2 |
| US-08 | Set up FR streaming recurrence and monitoring | Could | 3 |

---

## US-01 — Ingest FR cart events into bronze → silver

**As a** data engineer,
**I want** FR cart events to flow from the bronze raw layer into the silver layer with deduplication,
**So that** downstream analytics has a clean, de-duplicated view of French cart activity.

### Acceptance Criteria

- **Given** raw cart event records exist in the bronze `cart_events` ADLS path with `market_code = 'FR'`,
  **When** the pipeline `subs_0100_cart_events_br_to_si_fr_override` runs,
  **Then** only records with `market_code = 'FR'` AND `cart_origin IN ('WEB', 'MOBILE_APP', 'MARKETPLACE_FR')` are written to the silver table, deduplicated on `(cart_id, line_id, market_code)`.

- **Given** a cart event arrives with `cart_origin = 'IN_STORE'` for market `FR`,
  **When** the FR bronze-to-silver pipeline runs,
  **Then** the record is excluded (not written to silver).

- **Given** two records with the same `(cart_id, line_id, market_code='FR')` but different `event_ts`,
  **When** the pipeline runs,
  **Then** only the record with the latest `event_ts` is retained in silver.

- **Given** a new FR event is ingested,
  **When** the pipeline runs,
  **Then** audit columns `run_id`, `ingest_ts`, `source_system`, `market_code` are populated.

### Priority: Must
### Story Points: 5

---

## US-02 — Transform FR silver with FR-specific VAT and tax logic

**As a** data engineer,
**I want** FR silver records to have VAT rate, VAT amount, total incl. VAT, and tax flags computed,
**So that** the gold layer receives FR data already enriched with correct French tax values.

### Acceptance Criteria

- **Given** a FR silver record with `product_category = 'GROCERY'`,
  **When** the `subs_0110_cart_events_si_to_si_transformed_fr` pipeline runs,
  **Then** `applied_vat_rate = 0.055`, `fr_tax_flag = 'REDUCED'`, and `vat_amount = line_total * 0.055`.

- **Given** a FR silver record with `product_category = 'PHARMACY'`,
  **When** the pipeline runs,
  **Then** `applied_vat_rate = 0.021`, `fr_tax_flag = 'SUPER_REDUCED'`.

- **Given** a FR silver record with `product_category = 'ELECTRONICS'` and no special flag,
  **When** the pipeline runs,
  **Then** `applied_vat_rate = 0.20`, `fr_tax_flag = 'STANDARD'`.

- **Given** a FR silver record where `is_export_eligible = true`,
  **When** the pipeline runs,
  **Then** `applied_vat_rate = 0.00`, `fr_tax_flag = 'EXEMPT'`, `vat_amount = 0`.

- **Given** a FR silver record with `line_total = 160.00`,
  **When** the pipeline runs,
  **Then** `is_high_value = true` (threshold is €150 for FR).

### Priority: Must
### Story Points: 8

---

## US-03 — MERGE FR silver → gold with correct VAT computation

**As a** data engineer,
**I want** FR silver data to be MERGE-upserted into the gold `cart_events_gold` table on the natural key,
**So that** analytics dashboards have a single source of truth for FR cart data.

### Acceptance Criteria

- **Given** a FR silver record in `subs_0110_fr`,
  **When** the `subs_0120_cart_events_si_transformed_to_gold_fr` pipeline runs,
  **Then** the record is MERGE-inserted into `rm_gold_dr.cart_events_gold` on key `(cart_id, line_id, market_code)`.

- **Given** a gold record already exists for `(cart_id, line_id, market_code='FR')` with an older `gold_processed_ts`,
  **When** the pipeline runs with updated data,
  **Then** the gold record is updated (matched_update) and the new `gold_processed_ts` is written.

- **Given** the MERGE operation,
  **When** it executes,
  **Then** the gold record contains: `line_total_excl_vat`, `applied_vat_rate`, `vat_amount`, `line_total_incl_vat`, `fr_tax_flag`, `gold_processed_ts`.

### Priority: Must
### Story Points: 5

---

## US-04 — Deploy Unity Catalog schemas and pipeline IaC for FR

**As a** data platform engineer,
**I want** the Terraform IaC to provision FR-specific DLT pipelines and Unity Catalog grants,
**So that** the FR pipelines run with the correct catalog, schema, and permissions.

### Acceptance Criteria

- **Given** Terraform is applied with `fr_enabled = true`,
  **When** `terraform apply` is executed,
  **Then** three DLT pipeline resources are created: `subs_0100_br_to_si_fr`, `subs_0110_si_transformed_fr`, `subs_0120_si_to_gold_fr`.

- **Given** the `retailmart-analytics-pipelines` AAD group is assigned,
  **When** Terraform is applied,
  **Then** the group has SELECT and CREATE permissions on all RM schemas.

- **Given** the pipeline resources include a `count` or conditional,
  **When** `fr_enabled = false`,
  **Then** FR pipelines are NOT created.

### Priority: Must
### Story Points: 3

---

## US-05 — Capture audit lineage for FR pipeline runs

**As a** data governance engineer,
**I want** every FR pipeline run to be recorded in the `rm_audit.pipeline_audit_log`,
**So that** we can track row counts, freshness, and data quality over time.

### Acceptance Criteria

- **Given** the FR gold pipeline completes a run,
  **When** `subs_9990_audit_log` runs,
  **Then** a row is written with `market_code = 'FR'`, `run_id`, `row_count`, `distinct_carts`, `distinct_users`, and time range.

- **Given** a pipeline run,
  **When** audit is captured,
  **Then** `source_system = 'retailmart_cart_service'` and `audit_ingest_ts = current_timestamp()`.

### Priority: Should
### Story Points: 3

---

## US-06 — Validate FR VAT rates against reference data

**As a** data quality engineer,
**I want** FR silver/gold records to be validated against the `cart_vat_reference` table,
**So that** any discrepancies between computed and reference VAT rates are flagged.

### Acceptance Criteria

- **Given** a FR gold record,
  **When** a DQ check runs,
  **Then** if `applied_vat_rate` does not match the reference table for the given product category, a DQ violation is raised.

- **Given** the `cart_vat_reference` table is updated with a new FR rate,
  **When** the next pipeline run executes,
  **Then** new records use the updated rate (no retroactive reprocessing required).

### Priority: Should
### Story Points: 3

---

## US-07 — Configure ADLS Gen2 ACLs for FR data paths

**As a** data platform engineer,
**I want** ADLS ACLs to be set for the FR DLT state and data paths,
**So that** the FR pipelines can read/write their checkpoint and output data securely.

### Acceptance Criteria

- **Given** the FR pipelines are deployed,
  **When** ACL commands run,
  **Then** the `retailmart-analytics-pipelines` group has rwx on `delta/state/subs_0100_fr/`, `delta/state/subs_0110_fr/`, and `delta/state/subs_0120_fr/`.

- **Given** a user not in the analytics group,
  **When** they attempt to write to the FR silver/gold paths,
  **Then** access is denied.

### Priority: Should
### Story Points: 2

---

## US-08 — Set up FR streaming recurrence and monitoring

**As a** data engineer,
**I want** the FR pipelines to use streaming recurrence with monitoring alerts,
**So that** FR cart events are processed with minimal latency and issues are detected quickly.

### Acceptance Criteria

- **Given** the FR bronze-to-silver pipeline is running,
  **When** a monitoring alert is configured,
  **Then** an alert fires if the pipeline latency exceeds 5 minutes.

- **Given** the FR pipelines are in streaming mode,
  **When** the Databricks workspace is queried,
  **Then** the pipelines show `trigger.type = 'streaming'` with frequency = 60 seconds.

### Priority: Could
### Story Points: 3
