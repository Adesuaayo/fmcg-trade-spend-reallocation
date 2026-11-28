# Stage 2: Data acquisition and data dictionary

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Date: 2026-11-27
Every figure below was computed from the workbook itself, not from
documentation.

## 1. Source and licence

- **Source:** dunnhumby Source Files, "Breakfast at the Frat".
  `dunnhumby - Breakfast at the Frat.xlsx`, 31.6 MB, plus the supplied
  user guide PDF.
- **Provenance:** dunnhumby publishes this as a representation of real
  retail data rather than raw client data, and does not state how it was
  produced. This is declared in the README.
- **Licence:** dunnhumby's site terms permit download for research,
  personal or non-commercial use, unmodified. Redistribution requires
  prior written permission. **The workbook is therefore excluded from the
  repository**; the repo carries the code, the derived outputs and a
  download pointer.

## 2. Structure

Four sheets. In all three data sheets the column headers sit on **row 2**,
with a title banner on row 1. A naive `read_excel` reads the banner as
headers and produces an unusable frame.

| Sheet | Data rows | Key | Notes |
|---|---|---|---|
| Glossary | 24 definitions | - | Official data dictionary |
| dh Store Lookup | 79 | STORE_ID | 77 unique; 2 stores duplicated |
| dh Products Lookup | 58 | UPC | 55 appear in transactions |
| dh Transaction Data | 524,950 | WEEK_END_DATE + STORE_NUM + UPC | No duplicates |

The Glossary documents a `STORE_APPEAL` column that does not exist in the
store lookup. Documentation and file disagree; the file wins.

## 3. Grain and coverage

**Grain:** one row per store, product and week.

| | |
|---|---|
| Weeks | 156 distinct, 14 Jan 2009 to 4 Jan 2012, no gaps in the calendar |
| Stores | 77, in TX (43), OH (31), KY (4), IN (1) |
| Store tiers | Determinate for 75 stores: Mainstream 43, Value 19, Upscale 15. Two stores have no determinate tier (see 7a) |
| Products | 55 in transactions, 58 in lookup, from 17 manufacturers |
| Categories | 4, split into 7 sub-categories |
| Store-product series | 3,909 |
| Panel density | 86.1 percent (524,950 of 609,804 possible) |
| Series continuity | median 149 of 156 weeks observed; 86.6 percent of series have 100+ weeks; 37.8 percent fully unbroken |

Category composition: bag snacks is entirely pretzels (15 products); cold
cereal splits into all-family (7), kids (5) and adult (3); frozen pizza is
all premium (15); oral hygiene splits into antiseptic mouthwashes (8) and
rinses and sprays (5).

## 4. Field dictionary

| Field | Sheet | Type | Meaning, with what the profile shows |
|---|---|---|---|
| WEEK_END_DATE | transactions | date | Week ending date. 156 consecutive weeks |
| STORE_NUM | transactions | int | Joins to STORE_ID. 0 join failures |
| UPC | transactions, products | int | Product identifier. 0 join failures |
| UNITS | transactions | int | Units sold. 5 rows are zero |
| VISITS | transactions | int | Baskets containing the product |
| HHS | transactions | int | Purchasing households. Never exceeds VISITS |
| SPEND | transactions | float USD | Reconciles to UNITS x PRICE to the cent on every row |
| PRICE | transactions | float USD | Shelf price actually charged. 23 missing, 1 zero |
| BASE_PRICE | transactions | float USD | Non-promoted reference price. 185 missing |
| FEATURE | transactions | 0/1 | In the retailer's circular. Set on 44,251 rows (8.4 percent) |
| DISPLAY | transactions | 0/1 | Part of an in-store display. Set on 57,815 rows (11.0 percent) |
| TPR_ONLY | transactions | 0/1 | Shelf tag price cut with no display or feature. 70,734 rows (13.5 percent) |
| DESCRIPTION, MANUFACTURER, CATEGORY, SUB_CATEGORY, PRODUCT_SIZE | products | text | Product attributes |
| STORE_NAME, ADDRESS_CITY_NAME, ADDRESS_STATE_PROV_CODE, MSA_CODE | stores | text | Location |
| SEG_VALUE_NAME | stores | text | Price tier: Mainstream, Upscale, Value |
| PARKING_SPACE_QTY, SALES_AREA_SIZE_NUM, AVG_WEEKLY_BASKETS | stores | numeric | Store size and footfall proxies |

**There is no cost of goods anywhere in the data**, and no field records
what a display or a circular slot cost. Both are assumptions in the Excel
model.

## 5. The promotion encoding

The three flags are mutually exclusive in practice: TPR_ONLY is never set
together with FEATURE or DISPLAY on any of the 524,950 rows. They collapse
into five states.

| State | Rows | Share | Mean discount | Median discount |
|---|---|---|---|---|
| none | 375,564 | 71.5% | 0.0% | 0.0% |
| TPR only | 70,734 | 13.5% | 21.8% | 18.8% |
| display only | 34,401 | 6.6% | 11.5% | 9.4% |
| feature + display | 23,414 | 4.5% | 25.2% | 26.1% |
| feature only | 20,837 | 4.0% | 22.8% | 23.1% |

Two things to carry forward. **Display buys its volume at roughly half
the discount of every other mechanic**, which is the shape of the
expected headline and must now be tested properly rather than assumed.
And **14,384 promoted rows carry no price cut at all**, 9.6 percent of all
promoted rows, which gives a clean read on whether visibility alone moves
volume without giving away margin.

Discount depth varies widely inside every mechanic, from a 10th
percentile of 0 to a 90th percentile of 32 percent for display, and 11.6
to 36.7 percent for TPR. Mechanic and depth are therefore separable, which
is what makes the trade spend question answerable at all.

## 6. Identification: what the data will and will not support

The same product is promoted in some stores and not others in the same
week in **5,883 of 8,304 product-week cells, covering 377,407 rows, 71.9
percent of the data**: 90,509 treated against 286,898 contemporaneous
control.

That supports a within product-week cross-store estimate, which removes
seasonality and product appeal without assuming anything. But it is not
evenly available:

| Mechanic | Usable cells | Treated rows | Control rows | Median store coverage when active |
|---|---|---|---|---|
| TPR only | 3,924 | 56,014 | 170,015 | 14% |
| display only | 4,500 | 27,947 | 226,229 | 6% |
| feature only | 198 | 4,134 | 4,701 | 100% |
| feature + display | 181 | 2,414 | 4,118 | 100% |

**A circular feature runs chain-wide; a display is a store decision.**
When a feature is active for a product-week, the median share of stores
carrying it is 100 percent, against 6 percent for display. So TPR and
display get a strong design, and feature does not: its estimates rest on
across-time comparison, carry wider uncertainty, and must be reported with
that caveat. This is a finding about how the retailer executes, not only a
methodological nuisance, and it belongs in the report.

## 7. Known defects, to be logged at Stage 3

| Defect | Rows | Share | Proposed handling |
|---|---|---|---|
| VISITS greater than UNITS, impossible | 2,309 | 0.44% | Flag, keep, exclude from units-per-visit work |
| PRICE above BASE_PRICE | 6,047 | 1.15% | Discount floored at 0; investigate the 996 above 10% |
| PRICE above BASE_PRICE by more than 10% | 996 | 0.19% | Likely base price staleness; check before flooring |
| BASE_PRICE missing | 185 | 0.04% | Refill from the same series |
| PRICE missing | 23 | 0.00% | Refill from the same series |
| SPEND of zero | 24 | 0.00% | Inspect, likely drop |
| UNITS of zero with VISITS above zero | 5 | 0.00% | Drop from modelling |
| PRICE of zero | 1 | 0.00% | Treat as invalid, refill |
| Store duplicated with conflicting tier | 2 stores, 13,693 rows (2.61%) | - | Stores 4503 Rockwall and 17627 Flower Mound. See 7a. Excluded from tier-level conclusions only |
| Products in lookup absent from transactions | 3 | - | Out of scope, documented |
| Headers on row 2 | all sheets | - | Import with header offset |

Two checks came back clean and are worth stating: **SPEND reconciles to
UNITS times PRICE on every single row**, maximum gap zero, and **no row
has a price cut above 5 percent without a promotion flag set**, so the
flags capture every real discount.

### 7a. The two stores with no determinate tier

Stores 4503 (Rockwall, TX) and 17627 (Flower Mound, TX) each appear twice
in the store lookup, at sheet rows 25 and 64, and 42 and 57. The paired
rows are **identical in every field** (name, city, state, MSA code,
parking spaces, sales area, average weekly baskets) **except
SEG_VALUE_NAME**, which reads MAINSTREAM on one row and UPSCALE on the
other. This is one store recorded twice with contradictory tier labels,
not two stores sharing an identifier.

The tier counts depend entirely on how this is handled. Across all 79
lookup rows the split is Mainstream 43, Value 19, Upscale 17. Under
first-wins deduplication to 77 stores it is Upscale 15. Neither number is
a property of the data: 75 stores have a determinate tier and two do not.

**Inference was tested and rejected.** Because every other field is
identical, the tier cannot be resolved from within the row. Tested against
the 75 unambiguous stores, the tiers are not cleanly separable on store
characteristics either. Sales area ranges for Mainstream and Upscale
overlap on 44,547 to 85,710 square feet, containing 43 of those 56 stores
(Mann-Whitney p = 0.037). Average weekly baskets overlap on 12,176 to
43,893, containing 52 of 56 (p = 0.385). Parking space is recorded for
only 2 Upscale stores and is unusable.

Both ambiguous stores sit mid-distribution, and for one the two signals
disagree. Store 4503 sits at the 85th percentile of Mainstream and the
60th of Upscale on sales area, and at the 49th and 53rd on baskets: no
signal at all. Store 17627 sits at the 88th and 67th percentile on area,
pointing one way, but the 24th and 13th on baskets, pointing the other.
Assigning a tier would be a coin toss dressed as a method.

**Decision: both stores are excluded from tier-level conclusions and kept
everywhere else.** The cost is 13,693 rows, 2.61 percent of the data,
2.69 percent of units and 2.75 percent of spend, across 97 store-product
series spanning all 156 weeks. Every tier-level figure in the report
therefore rests on 75 stores, and says so.

## 8. Known biases

1. **Selection into treatment.** Promotions are chosen, not assigned. The
   cross-store design in section 6 addresses contemporaneous confounding
   for TPR and display, not anticipation of store-level demand.
2. **One retailer, one period, four categories.** No cross-retailer or
   competitive context exists outside these categories.
3. **Promotion exposure is near-uniform across store tiers**, between 23
   and 33 percent of rows in every tier and category combination. Tier
   differences in the results will therefore be differences in response,
   not in exposure. That is convenient and should be stated rather than
   assumed.
4. **Unmeasured cost.** With no cost of goods and no mechanic fee, the
   money answer is only as good as two declared assumptions.
5. **Vintage and geography.** 2009 to 2012, United States. Not current,
   and not Nigeria.
