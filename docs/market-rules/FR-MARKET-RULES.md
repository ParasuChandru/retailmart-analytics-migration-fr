# FR Market Rules — France Territory Override

**Programme**: RetailMart Analytics Migration
**Market**: FR (France)
**Version**: 1.0
**Date**: 2026-05-26

## 1. VAT / Tax Rates

France uses a multi-tier VAT system. The following rates apply:

| VAT Tier | Rate | Applicable Categories |
|----------|------|----------------------|
| STANDARD | 20.0% | Default for all categories not listed below |
| REDUCED | 5.5% | GROCERY, BOOK |
| SUPER_REDUCED | 2.1% | PHARMACY, NEWSPAPER |
| EXEMPT | 0.0% | Export eligible, intra-EU reverse charge |

### FR Tax Flag (`fr_tax_flag`)

| Condition | `fr_tax_flag` value |
|-----------|-------------------|
| `vat_rate = 0.00` | `EXEMPT` |
| `vat_rate = 0.021` | `SUPER_REDUCED` |
| `vat_rate = 0.055` | `REDUCED` |
| `vat_rate = 0.20` | `STANDARD` |
| Other / null | `UNKNOWN` |

## 2. Cart Origin Filter

Only the following cart origins are ingested for FR:

| Origin | Ingested? |
|--------|-----------|
| WEB | ✅ |
| MOBILE_APP | ✅ |
| MARKETPLACE_FR | ✅ |
| IN_STORE | ❌ (excluded — FR has no physical stores) |
| PARTNER | ❌ (excluded) |

**Pipeline**: `subs_0100_cart_events_br_to_si_fr_override`

## 3. Recurrence

| Pipeline | Type | Frequency |
|----------|------|-----------|
| `subs_0100_br_to_si_fr` | Streaming | Every 60 seconds |
| `subs_0110_si_transformed_fr` | Streaming | Every 60 seconds |
| `subs_0120_si_to_gold_fr` | Batch | Every 300 seconds |

## 4. High-Value Threshold

| Market | Threshold (EUR) |
|--------|----------------|
| GB | €200 |
| DE | €200 |
| **FR** | **€150** |

## 5. Currency

| Market | Currency Code |
|--------|--------------|
| GB | GBP |
| DE | EUR |
| **FR** | **EUR** |

## 6. Product Categories (FR)

| Category | VAT Tier | VAT Rate |
|----------|----------|----------|
| GROCERY | REDUCED | 5.5% |
| BOOK | REDUCED | 5.5% |
| PHARMACY | SUPER_REDUCED | 2.1% |
| NEWSPAPER | SUPER_REDUCED | 2.1% |
| ELECTRONICS | STANDARD | 20.0% |
| CLOTHING | STANDARD | 20.0% |
| OTHER | STANDARD | 20.0% |
| (export_eligible=true) | EXEMPT | 0.0% |

## 7. Compliance Notes

- FR e-invoicing requirements: All gold records for FR must include `vat_amount` and `line_total_incl_vat`.
- The `fr_tax_flag` is used for downstream tax reporting.
- Reverse charge mechanism: `is_export_eligible = true` → VAT exempt (0%).
- French data residency: All FR data must remain within EU regions.
- GDPR applies: PII fields (`user_id`, `session_id`) must be hashed at bronze layer before leaving France.
