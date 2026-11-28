# Stage 3: Cleaning log

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Date: 2026-11-27
Pipeline: `python/build_warehouse.py` with `04-sql/02_staging.sql`, into
DuckDB at `03-data-clean/trade_spend.duckdb`. Counts below are emitted by
the pipeline to `03-data-clean/pipeline_counts.json` on every run, so this
log is reproducible rather than transcribed.

**Principle: nothing is dropped.** Every rule sets a flag. The row count
is identical from raw to mart (524,950). Exclusions happen at the point of
analysis, using the flags, and each analysis states which flags it
excluded.

## R1. Import

Column headers sit on row 2 of all three data sheets, with a title banner
on row 1. Read with a header offset, then drop fully blank trailing rows.
Without the offset the banner becomes the header and the frame is unusable.

| Sheet | Rows read |
|---|---|
| dh Transaction Data | 524,950 |
| dh Store Lookup | 79 |
| dh Products Lookup | 58 |

## R2. Stores: 79 lookup rows to 77 stores

Stores **4503 (Rockwall, TX)** and **17627 (Flower Mound, TX)** each
appear twice, identical in every field except `SEG_VALUE_NAME`, which
reads MAINSTREAM on one row and UPSCALE on the other.

Rather than keep the first label, `tier` is set to NULL for both and
`tier_undetermined` is set true. Reasoning and the rejected alternatives
are in Stage 2, section 7a: the two rows carry no other distinguishing
field, and tier is not reliably inferable from store characteristics
(Mainstream and Upscale sales-area ranges overlap on 43 of 56 stores,
average weekly baskets on 52 of 56).

- Stores after dedup: **77**
- Stores with undetermined tier: **2**, covering **13,693 transaction
  rows (2.61 percent)**
- Effect: every tier-level figure rests on 75 stores and says so. All
  other analysis uses all 77.

## R3. Products

58 products in the lookup, of which **3 never appear in any transaction**.
They are retained in the dimension and flagged `never_transacted`, so the
join is complete and the absence is visible rather than silent. 55
products carry transactions.

## R4. Transaction key

524,950 rows on `week_end_date + store_id + upc`. **Zero duplicates.**

## R5. Invalid price: 24 rows (0.005 percent)

24 rows have `SPEND = 0`. These are not independent of the price defects:
23 of them have a missing `PRICE` and 1 has `PRICE = 0`. It is a single
recording failure, not three.

Price cannot be recovered arithmetically, because `SPEND` is zero on all
of them, so `SPEND / UNITS` yields nothing. 18 of the 24 do record units
sold, so the units are real while the money is not.

Flagged `price_invalid`. Units are retained for volume counts. Price,
discount and revenue are null for these rows.

## R6. Missing base price: 185 rows

Filled from the nearest non-null `BASE_PRICE` in the same store-product
series, backwards first, then forwards.

- Filled: **172**
- Unrecoverable, series has no base price at all: **13**, flagged
  `base_price_unrecoverable`

## R7. Shelf price above base price: 6,079 rows (1.16 percent)

**This is not corrupt data and the first reading of it was wrong.** The
initial hypothesis was thin-volume noise. The data says the opposite:
these rows have a *higher* median unit volume than the rest (30 against
10), and **100 percent of them carry a promotion flag**.

Inspecting a series shows why. `BASE_PRICE` holds flat for weeks at a
time while the shelf price moves around it. It is a sticky reference
price, not a weekly figure, and it drifts away from what is actually
charged.

Consequences:

- `discount_depth` is computed as `1 - price / base_price` and **floored
  at zero**, so a drifted reference cannot produce a negative discount.
- Rows are flagged `price_above_base` (6,079) and
  `price_above_base_10pc` (1,021).
- A second, independent reference price is derived (R8), because a trade
  spend case rests on discount depth and a sticky reference would bias
  the cost side.

Note on counts: against the raw `BASE_PRICE` the figures are 6,047 and
996. They rise to 6,079 and 1,021 because R6 made 185 previously
unevaluable rows evaluable, and 32 of those sit above the filled base.
The difference is arithmetic, not a change of method.

## R8. Derived reference price

`ref_price_derived` is the median shelf price across the series' own
un-promoted, price-valid weeks, computed per store-product.
`discount_depth_derived` follows from it.

Comparing the two on the 524,913 rows where both exist:

| | Supplied base price | Derived reference |
|---|---|---|
| Mean discount depth | 5.78% | 6.78% |
| Correlation between the two | 0.858 | |

**The supplied base price understates discount depth by roughly one
percentage point on average**, which is the direction a sticky,
lagging reference would produce. Every money figure in this case will be
reported on the supplied base price and re-run on the derived reference
as a robustness check, with both stated.

## R9. More baskets than units: 2,309 rows (0.44 percent)

`VISITS > UNITS` is impossible as defined: a basket containing the product
must contain at least one unit. The gap is small (median 2, maximum 12,
and 39 percent of cases are a gap of exactly one), and these are not
thin-volume rows (median 13 units). `HHS` also exceeds `UNITS` on 1,737 of
them. The likely cause is returns netted off units without a matching
adjustment to baskets, but the data cannot confirm it.

Flagged `visits_exceed_units`. Retained everywhere, excluded only from
units-per-visit and basket-size measures.

## R10. Zero units: 5 rows

All five record `UNITS = 0` with `VISITS > 0`, and all five are also
`price_invalid`. Flagged `zero_units`, excluded from modelling.

## R11. Promotion state

`FEATURE`, `DISPLAY` and `TPR_ONLY` are binary. `TPR_ONLY` is never set
together with either of the others on any of the 524,950 rows, so the name
is literal and the three collapse into five mutually exclusive states.

| State | Rows | Share | Mean discount depth |
|---|---|---|---|
| none | 375,564 | 71.5% | 0.0% |
| TPR only | 70,734 | 13.5% | 21.8% |
| display only | 34,401 | 6.6% | 12.3% |
| feature + display | 23,414 | 4.5% | 25.2% |
| feature only | 20,837 | 4.0% | 22.9% |

## R12. Model eligibility

A row is `model_eligible` when it is not `price_invalid`, not
`zero_units`, and has a usable base price.

- Eligible: **524,913**
- Excluded: **37** = 24 `price_invalid` plus 13 `base_price_unrecoverable`.
  The 5 `zero_units` rows are a subset of `price_invalid`, which is why 37
  and not 42.

That is **0.007 percent of the data excluded from modelling**. Everything
else is retained with flags.

## Validation

Run on every pipeline execution. All passed.

| Check | Result |
|---|---|
| Row count preserved raw to mart | 524,950 to 524,950, true |
| Duplicate keys in staging | 0 |
| Transaction rows failing the store join | 0 |
| Transaction rows failing the product join | 0 |
| `spend` reconciles to `units x price` within $0.01 | 0 failures |
| Negative discount depth after flooring | 0 |
| Distinct promotion states | 5 |
| Distinct store tiers excluding undetermined | 3 |

Two of these are worth carrying into the write-up because they are
unusually clean for retail data: **spend reconciles to units times price
to the cent on every single row**, and **no row has a price cut above 5
percent without a promotion flag set**, so the flags capture every real
discount in the file.

## What is excluded from what

| Analysis | Excludes | Rows lost |
|---|---|---|
| Any modelling | `model_eligible = false` | 37 |
| Tier-level conclusions | `tier_undetermined` | 13,693 |
| Units-per-visit, basket size | `visits_exceed_units` | 2,309 |
| Discount depth, revenue | `price_invalid` | 24 |

No analysis in this case excludes a row without naming the flag and the
count.
