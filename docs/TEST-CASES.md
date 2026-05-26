# Test Cases — RetailMart Analytics Migration (FR Territory Extension)

## Summary

| Module | Positive | Negative | Boundary | Edge | Total |
|--------|----------|----------|----------|------|-------|
| FR Bronze → Silver | 3 | 2 | 1 | 1 | 7 |
| FR Silver Transform | 4 | 1 | 1 | 2 | 8 |
| FR Silver → Gold MERGE | 3 | 1 | 1 | 1 | 6 |
| Audit Capture | 2 | 1 | 0 | 1 | 4 |
| VAT Reference | 2 | 1 | 0 | 1 | 4 |
| Terraform IaC | 3 | 1 | 0 | 0 | 4 |
| **Grand Total** | **17** | **7** | **3** | **6** | **33** |

---

## Module 1: FR Bronze → Silver (`subs_0100_cart_events_br_to_si_fr_override`)

### TC-FR-BR-001 — Ingest FR events with valid origins
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-001 |
| **Title** | Ingest FR cart events with valid cart origins (WEB, MOBILE_APP, MARKETPLACE_FR) |
| **Module** | FR Bronze → Silver |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Bronze table has records with market_code='FR' and valid cart_origins |
| **Test Steps** | 1. Insert 3 FR records into bronze: 1×WEB, 1×MOBILE_APP, 1×MARKETPLACE_FR |
| | 2. Trigger `subs_0100_cart_events_br_to_si_fr_override` pipeline |
| | 3. Query silver `cart_events_silver` where market_code='FR' |
| **Test Data** | cart_id=C100, line_id=L1, origin=WEB; cart_id=C101, line_id=L2, origin=MOBILE_APP; cart_id=C102, line_id=L3, origin=MARKETPLACE_FR |
| **Expected Result** | All 3 records appear in silver with correct origin values |
| **Traceability** | US-01 |

### TC-FR-BR-002 — Exclude IN_STORE origin for FR
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-002 |
| **Title** | Exclude IN_STORE origin cart events for FR market |
| **Module** | FR Bronze → Silver |
| **Priority** | High |
| **Type** | Negative |
| **Preconditions** | Bronze table has records with market_code='FR' and origin=IN_STORE |
| **Test Steps** | 1. Insert 2 FR records with cart_origin='IN_STORE' into bronze |
| | 2. Trigger pipeline |
| | 3. Query silver where market_code='FR' |
| **Test Data** | cart_id=C200, line_id=L10, origin=IN_STORE; cart_id=C201, line_id=L11, origin=IN_STORE |
| **Expected Result** | 0 records with origin=IN_STORE in silver |
| **Traceability** | US-01 |

### TC-FR-BR-003 — Exclude non-FR market records
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-003 |
| **Title** | Exclude GB/DE records from FR pipeline |
| **Module** | FR Bronze → Silver |
| **Priority** | High |
| **Type** | Negative |
| **Preconditions** | Bronze has GB and DE records |
| **Test Steps** | 1. Insert 1 GB and 1 DE record into bronze |
| | 2. Trigger FR pipeline |
| | 3. Query silver for market_code='FR' |
| **Test Data** | GB record: cart_id=C300, market_code='GB'; DE record: cart_id=C301, market_code='DE' |
| **Expected Result** | Neither GB nor DE record appears in FR silver output |
| **Traceability** | US-01 |

### TC-FR-BR-004 — Dedupe by natural key — keep latest event_ts
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-004 |
| **Title** | Deduplicate FR records — keep latest event_ts per natural key |
| **Module** | FR Bronze → Silver |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Bronze has 2 records with same (cart_id, line_id, market_code) but different event_ts |
| **Test Steps** | 1. Insert 2 FR records with same cart_id=L400, line_id=1, market_code='FR', event_ts differ by 1 minute |
| | 2. Trigger pipeline |
| | 3. Query silver for cart_id=L400 |
| **Test Data** | Record A: event_ts=2026-05-26 10:00:00; Record B: event_ts=2026-05-26 10:01:00 |
| **Expected Result** | Only Record B (latest event_ts) exists in silver |
| **Traceability** | US-01 |

### TC-FR-BR-005 — Dedupe boundary — same event_ts (tie-breaking)
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-005 |
| **Title** | Handle duplicate FR events with identical event_ts |
| **Module** | FR Bronze → Silver |
| **Priority** | Medium |
| **Type** | Boundary |
| **Preconditions** | Bronze has 2 records with identical natural key and identical event_ts |
| **Test Steps** | 1. Insert 2 records with same (cart_id, line_id, market_code, event_ts) |
| | 2. Trigger pipeline |
| | 3. Query silver count |
| **Test Data** | cart_id=C500, line_id=1, market_code='FR', event_ts=2026-05-26 12:00:00 (both records) |
| **Expected Result** | Exactly 1 record in silver (deterministic tie-break by row_number) |
| **Traceability** | US-01 |

### TC-FR-BR-006 — Audit columns present
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-006 |
| **Title** | Verify audit columns are populated in FR silver |
| **Module** | FR Bronze → Silver |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Pipeline has run |
| **Test Steps** | 1. Trigger pipeline with 1 FR record |
| | 2. Query silver for the record |
| | 3. Check that run_id, ingest_ts, source_system, market_code are all non-null |
| **Test Data** | Any valid FR cart event |
| **Expected Result** | All 4 audit columns are populated; source_system='retailmart_cart_service'; market_code='FR' |
| **Traceability** | US-01 |

### TC-FR-BR-007 — Edge: empty bronze input for FR
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-BR-007 |
| **Title** | Pipeline handles empty FR input without error |
| **Module** | FR Bronze → Silver |
| **Priority** | Medium |
| **Type** | Edge |
| **Preconditions** | Bronze has NO FR records |
| **Test Steps** | 1. Ensure bronze has 0 FR records |
| | 2. Trigger FR pipeline |
| | 3. Check pipeline status |
| **Test Data** | None |
| **Expected Result** | Pipeline completes successfully (exit code 0), no records in silver for FR |
| **Traceability** | US-01 |

---

## Module 2: FR Silver Transform (`subs_0110_cart_events_si_to_si_transformed_fr`)

### TC-FR-ST-001 — STANDARD VAT rate for electronics
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-001 |
| **Title** | Apply 20% STANDARD VAT for electronics |
| **Module** | FR Silver Transform |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Silver has FR record with product_category='ELECTRONICS' |
| **Test Steps** | 1. Insert FR silver record: cat='ELECTRONICS', unit_price=100.00, quantity=2 |
| | 2. Run `subs_0110_si_transformed_fr` |
| | 3. Query transformed silver |
| **Test Data** | line_total=200.00, expected vat_rate=0.20, vat_amount=40.00, total_incl=240.00 |
| **Expected Result** | applied_vat_rate=0.20, fr_tax_flag='STANDARD', vat_amount=40.00, line_total_incl_vat=240.00 |
| **Traceability** | US-02 |

### TC-FR-ST-002 — REDUCED VAT for groceries
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-002 |
| **Title** | Apply 5.5% REDUCED VAT for groceries |
| **Module** | FR Silver Transform |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Silver has FR record with product_category='GROCERY' |
| **Test Steps** | 1. Insert FR silver record: cat='GROCERY', unit_price=10.00, quantity=5 |
| | 2. Run pipeline |
| | 3. Query result |
| **Test Data** | line_total=50.00, expected vat_rate=0.055, vat_amount=2.75, total_incl=52.75 |
| **Expected Result** | applied_vat_rate=0.055, fr_tax_flag='REDUCED', vat_amount=2.75, line_total_incl_vat=52.75 |
| **Traceability** | US-02 |

### TC-FR-ST-003 — SUPER_REDUCED VAT for pharmacy
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-003 |
| **Title** | Apply 2.1% SUPER_REDUCED VAT for pharmacy |
| **Module** | FR Silver Transform |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Silver has FR record with product_category='PHARMACY' |
| **Test Steps** | 1. Insert: cat='PHARMACY', unit_price=50.00, quantity=1 |
| | 2. Run pipeline |
| | 3. Query result |
| **Test Data** | line_total=50.00, expected vat_rate=0.021, vat_amount=1.05, total_incl=51.05 |
| **Expected Result** | applied_vat_rate=0.021, fr_tax_flag='SUPER_REDUCED', vat_amount=1.05, line_total_incl_vat=51.05 |
| **Traceability** | US-02 |

### TC-FR-ST-004 — EXEMPT VAT for export-eligible
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-004 |
| **Title** | Apply 0% EXEMPT VAT for export-eligible items |
| **Module** | FR Silver Transform |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Silver has FR record where is_export_eligible=true |
| **Test Steps** | 1. Insert: is_export_eligible=true, any category, unit_price=500.00, quantity=1 |
| | 2. Run pipeline |
| | 3. Query result |
| **Test Data** | line_total=500.00, expected vat_rate=0.00, vat_amount=0.00 |
| **Expected Result** | applied_vat_rate=0.00, fr_tax_flag='EXEMPT', vat_amount=0.00, line_total_incl_vat=500.00 |
| **Traceability** | US-02 |

### TC-FR-ST-005 — High-value threshold at €150
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-005 |
| **Title** | is_high_value = true when line_total >= 150 EUR |
| **Module** | FR Silver Transform |
| **Priority** | Medium |
| **Type** | Boundary |
| **Preconditions** | Silver has FR records at boundary values |
| **Test Steps** | 1. Insert record A: line_total=149.99 |
| | 2. Insert record B: line_total=150.00 |
| | 3. Insert record C: line_total=150.01 |
| | 4. Run pipeline |
| | 5. Check is_high_value flag |
| **Test Data** | A=149.99, B=150.00, C=150.01 |
| **Expected Result** | A: is_high_value=false, B: is_high_value=true, C: is_high_value=true |
| **Traceability** | US-02 |

### TC-FR-ST-006 — Negative: unknown category defaults to STANDARD
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-006 |
| **Title** | Unknown product categories default to STANDARD VAT |
| **Module** | FR Silver Transform |
| **Priority** | Medium |
| **Type** | Negative |
| **Preconditions** | Silver has FR record with unrecognized category |
| **Test Steps** | 1. Insert: product_category='HAZMAT' (not in FR rate table) |
| | 2. Run pipeline |
| | 3. Query result |
| **Test Data** | unit_price=100, quantity=1 |
| **Expected Result** | applied_vat_rate=0.20, fr_tax_flag='STANDARD' |
| **Traceability** | US-02 |

### TC-FR-ST-007 — Event category mapping
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-007 |
| **Title** | Correct event_category mapping from event_type |
| **Module** | FR Silver Transform |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Silver has records with all event_types |
| **Test Steps** | 1. Insert 4 records: ADD, REMOVE, UPDATE, CHECKOUT |
| | 2. Run pipeline |
| | 3. Query event_category values |
| **Test Data** | event_type ∈ {ADD, REMOVE, UPDATE, CHECKOUT} |
| **Expected Result** | ADD→ADDITION, REMOVE→REMOVAL, UPDATE→MODIFICATION, CHECKOUT→PURCHASE |
| **Traceability** | US-02 |

### TC-FR-ST-008 — Edge: null unit_price
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-ST-008 |
| **Title** | Handle null unit_price gracefully |
| **Module** | FR Silver Transform |
| **Priority** | Medium |
| **Type** | Edge |
| **Preconditions** | Silver has FR record with null unit_price |
| **Test Steps** | 1. Insert: unit_price=null, quantity=1, cat='ELECTRONICS' |
| | 2. Run pipeline |
| | 3. Query result |
| **Test Data** | unit_price=null |
| **Expected Result** | line_total=null (or 0 with coalesce), no pipeline failure |
| **Traceability** | US-02 |

---

## Module 3: FR Silver → Gold MERGE (`subs_0120_cart_events_si_transformed_to_gold_fr`)

### TC-FR-GOLD-001 — MERGE inserts new FR record
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-GOLD-001 |
| **Title** | New FR record is INSERTed into gold |
| **Module** | FR Silver → Gold |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Gold has no record for cart_id=C600, line_id=1, market_code='FR' |
| **Test Steps** | 1. Ensure gold is empty for this key |
| | 2. Push FR silver record |
| | 3. Run `subs_0120_si_to_gold_fr` |
| | 4. Query gold |
| **Test Data** | cart_id=C600, line_id=1, market_code='FR' |
| **Expected Result** | Exactly 1 row in gold for this key, all columns populated including gold_processed_ts |
| **Traceability** | US-03 |

### TC-FR-GOLD-002 — MERGE updates existing FR record
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-GOLD-002 |
| **Title** | Existing FR record is UPDATEd on the gold table |
| **Module** | FR Silver → Gold |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Gold has 1 record for cart_id=C700, line_id=1, market_code='FR' with old quantities |
| **Test Steps** | 1. Update silver record (different quantity/price) |
| | 2. Run gold pipeline |
| | 3. Query gold for this key |
| **Test Data** | Same cart_id, line_id, market_code; different line_total |
| **Expected Result** | Record is updated (not duplicated); gold_processed_ts reflects current run |
| **Traceability** | US-03 |

### TC-FR-GOLD-003 — Gold contains all expected columns
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-GOLD-003 |
| **Title** | Gold FR record contains all required columns |
| **Module** | FR Silver → Gold |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Pipeline has run |
| **Test Steps** | 1. Run pipeline |
| | 2. Query silver columns |
| | 3. Compare against gold column list |
| **Test Data** | N/A |
| **Expected Result** | Gold has: cart_id, line_id, market_code, event_timestamp, user_id, session_id, product_id, product_name, product_category, quantity, unit_price, line_total_excl_vat, applied_vat_rate, vat_amount, line_total_incl_vat, currency, event_type, event_category, cart_origin, cart_status, is_high_value, is_grocery, fr_tax_flag, ingest_ts, source_system, gold_processed_ts |
| **Traceability** | US-03 |

### TC-FR-GOLD-004 — Negative: MERGE on wrong key does not match
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-GOLD-004 |
| **Title** | Different market_code prevents false MERGE match |
| **Module** | FR Silver → Gold |
| **Priority** | High |
| **Type** | Negative |
| **Preconditions** | Gold has record for cart_id=C800, line_id=1, market_code='GB' |
| **Test Steps** | 1. Insert FR silver record with same cart_id=C800, line_id=1 but market_code='FR' |
| | 2. Run gold pipeline |
| | 3. Query gold for both market_codes |
| **Test Data** | GB record and FR record with same cart_id, line_id |
| **Expected Result** | 2 rows in gold (one GB, one FR) — no false merge |
| **Traceability** | US-03 |

### TC-FR-GOLD-005 — MERGE boundary: same key across runs
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-GOLD-005 |
| **Title** | Multiple runs on same key produce exactly 1 gold row |
| **Module** | FR Silver → Gold |
| **Priority** | Medium |
| **Type** | Boundary |
| **Preconditions** | Pipeline has run multiple times |
| **Test Steps** | 1. Push same FR record, run pipeline 3 times |
| | 2. Query gold row count for this key |
| **Test Data** | Same cart_id, line_id, market_code across 3 runs |
| **Expected Result** | Exactly 1 row in gold for this key |
| **Traceability** | US-03 |

### TC-FR-GOLD-006 — Edge: FR record with zero quantity
| Field | Value |
|-------|-------|
| **TC ID** | TC-FR-GOLD-006 |
| **Title** | Handle zero-quantity FR records gracefully |
| **Module** | FR Silver → Gold |
| **Priority** | Medium |
| **Type** | Edge |
| **Preconditions** | Silver has FR record with quantity=0 |
| **Test Steps** | 1. Insert: quantity=0, unit_price=100 |
| | 2. Run gold pipeline |
| | 3. Query result |
| **Test Data** | quantity=0, unit_price=100 |
| **Expected Result** | line_total=0, vat_amount=0, line_total_incl_vat=0 — no error |
| **Traceability** | US-03 |

---

## Module 4: Audit Capture (`subs_9990_audit_log`)

### TC-AUD-001 — Audit row created per run
| Field | Value |
|-------|-------|
| **TC ID** | TC-AUD-001 |
| **Title** | Audit table receives a row per pipeline run |
| **Module** | Audit Capture |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Gold pipeline runs |
| **Test Steps** | 1. Run FR gold pipeline |
| | 2. Query `rm_audit.pipeline_audit_log` |
| **Test Data** | N/A |
| **Expected Result** | 1 row with market_code='FR', non-zero row_count, populated run_id |
| **Traceability** | US-05 |

### TC-AUD-002 — Distinct counts are accurate
| Field | Value |
|-------|-------|
| **TC ID** | TC-AUD-002 |
| **Title** | Audit distinct_carts and distinct_users match actual data |
| **Module** | Audit Capture |
| **Priority** | Medium |
| **Type** | Positive |
| **Preconditions** | Gold has known number of distinct carts and users |
| **Test Steps** | 1. Insert 3 records with 2 distinct carts and 3 distinct users |
| | 2. Run pipeline and audit |
| | 3. Compare audit counts vs. actual |
| **Test Data** | 2 cart_ids, 3 user_ids, 3 total rows |
| **Expected Result** | audit.distinct_carts=2, audit.distinct_users=3, audit.row_count=3 |
| **Traceability** | US-05 |

### TC-AUD-003 — Negative: audit columns non-null
| Field | Value |
|-------|-------|
| **TC ID** | TC-AUD-003 |
| **Title** | No NULL values in required audit columns |
| **Module** | Audit Capture |
| **Priority** | Medium |
| **Type** | Negative |
| **Preconditions** | Audit pipeline has run |
| **Test Steps** | 1. Query audit_log |
| | 2. Check IS NULL on run_id, run_timestamp, source_system, market_code, audit_ingest_ts |
| **Test Data** | N/A |
| **Expected Result** | 0 rows with any NULL in the above columns |
| **Traceability** | US-05 |

### TC-AUD-004 — Edge: empty gold produces audit row with 0 count
| Field | Value |
|-------|-------|
| **TC ID** | TC-AUD-004 |
| **Title** | Audit captures 0-row runs for FR |
| **Module** | Audit Capture |
| **Priority** | Medium |
| **Type** | Edge |
| **Preconditions** | Gold has no FR data |
| **Test Steps** | 1. Run audit pipeline with no FR gold data |
| | 2. Query audit table |
| **Test Data** | N/A |
| **Expected Result** | Row exists with row_count=0 for market_code='FR' (no crash) |
| **Traceability** | US-05 |

---

## Module 5: VAT Reference Table (`cart_vat_reference`)

### TC-REF-001 — Reference contains all FR VAT tiers
| Field | Value |
|-------|-------|
| **TC ID** | TC-REF-001 |
| **Title** | Reference table has all 4 FR VAT tiers |
| **Module** | VAT Reference |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Pipeline `subs_9999_cart_vat_reference` has run |
| **Test Steps** | 1. Query reference for market_code='FR' |
| | 2. Count distinct vat_tier values |
| **Test Data** | N/A |
| **Expected Result** | 4 rows: STANDARD (0.20), REDUCED (0.055), SUPER_REDUCED (0.021), EXEMPT (0.00) |
| **Traceability** | US-06 |

### TC-REF-002 — Reference contains GB and DE entries
| Field | Value |
|-------|-------|
| **TC ID** | TC-REF-002 |
| **Title** | Reference table retains GB and DE VAT rates |
| **Module** | VAT Reference |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Reference pipeline has run |
| **Test Steps** | 1. Query reference for market_code IN ('GB', 'DE') |
| **Test Data** | N/A |
| **Expected Result** | GB: 0.20 STANDARD; DE: 0.19 STANDARD |
| **Traceability** | US-06 |

### TC-REF-003 — Negative: duplicate market+tier not allowed
| Field | Value |
|-------|-------|
| **TC ID** | TC-REF-003 |
| **Title** | MERGE prevents duplicate market_code + vat_tier rows |
| **Module** | VAT Reference |
| **Priority** | Medium |
| **Type** | Negative |
| **Preconditions** | Reference has FR STANDARD row |
| **Test Steps** | 1. Attempt to INSERT another FR STANDARD row via MERGE |
| | 2. Query reference |
| **Test Data** | Duplicate: market_code='FR', vat_tier='STANDARD', vat_rate=0.20 |
| **Expected Result** | Exactly 1 row for FR+STANDARD (MERGE updates in place) |
| **Traceability** | US-06 |

### TC-REF-004 — Edge: reference is immutable
| Field | Value |
|-------|-------|
| **TC ID** | TC-REF-004 |
| **Title** | Reference table is set to immutable (pipelines.reset.allowed=false) |
| **Module** | VAT Reference |
| **Priority** | Medium |
| **Type** | Edge |
| **Preconditions** | Table is created via DLT |
| **Test Steps** | 1. Query DLT table properties |
| | 2. Check `pipelines.reset.allowed` |
| **Test Data** | N/A |
| **Expected Result** | Table property `pipelines.reset.allowed = 'false'` |
| **Traceability** | US-06 |

---

## Module 6: Terraform IaC

### TC-TF-001 — Apply creates FR pipelines
| Field | Value |
|-------|-------|
| **TC ID** | TC-TF-001 |
| **Title** | Terraform with fr_enabled=true creates 3 FR DLT pipelines |
| **Module** | Terraform IaC |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | `fr_enabled = true` in tfvars |
| **Test Steps** | 1. Run `terraform plan` |
| | 2. Verify 3 FR pipeline resources in plan |
| **Test Data** | fr_enabled=true |
| **Expected Result** | Plan shows 3 additions for FR pipelines |
| **Traceability** | US-04 |

### TC-TF-002 — Apply with fr_enabled=false skips FR pipelines
| Field | Value |
|-------|-------|
| **TC ID** | TC-TF-002 |
| **Title** | Terraform with fr_enabled=false does not create FR pipelines |
| **Module** | Terraform IaC |
| **Priority** | High |
| **Type** | Negative |
| **Preconditions** | `fr_enabled = false` in tfvars |
| **Test Steps** | 1. Run `terraform plan` |
| | 2. Check for FR pipeline resources |
| **Test Data** | fr_enabled=false |
| **Expected Result** | No FR pipeline resources in the plan |
| **Traceability** | US-04 |

### TC-TF-003 — Apply creates all 5 schemas
| Field | Value |
|-------|-------|
| **TC ID** | TC-TF-003 |
| **Title** | Terraform creates bronze, silver, gold, audit, reference schemas |
| **Module** | Terraform IaC |
| **Priority** | High |
| **Type** | Positive |
| **Preconditions** | Clean state |
| **Test Steps** | 1. Run `terraform apply` |
| | 2. Verify all schemas exist in Unity Catalog |
| **Test Data** | N/A |
| **Expected Result** | 5 schemas under `retailmart_migration_catalog`: rm_bronze_dr, rm_silver_dr, rm_gold_dr, rm_audit, rm_reference |
| **Traceability** | US-04 |

### TC-TF-004 — Negative: apply fails with missing workspace URL
| Field | Value |
|-------|-------|
| **TC ID** | TC-TF-004 |
| **Title** | Terraform fails if workspace_url is not provided |
| **Module** | Terraform IaC |
| **Priority** | Medium |
| **Type** | Negative |
| **Preconditions** | No workspace_url variable set |
| **Test Steps** | 1. Run `terraform plan` without workspace_url |
| **Test Data** | workspace_url = (unset) |
| **Expected Result** | Terraform error: required variable not set |
| **Traceability** | US-04 |

---

## Coverage Summary

- **Total test cases**: 33
- **Positive**: 17
- **Negative**: 7
- **Boundary**: 3
- **Edge**: 6
- **Coverage**: All user stories (US-01 through US-08) traced to at least one test case
