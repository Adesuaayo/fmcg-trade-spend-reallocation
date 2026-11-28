# Stage 6: Quantification

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Date: 2026-11-27
Scripts: `python/06_quantify.py`, `python/06b_quantify.py`.
All figures annualised over the 156-week window. US dollars throughout.

---

## 1. What is computed and what is assumed

**Computed from the data, no assumption:** every discount dollar. The
workbook carries base price, shelf price and units on every row, so the
money given away at the shelf is observed, not modelled. This is the cost
side of a price promotion in full.

**Taken from Stage 5:** the lift each mechanic produces, with its
confidence interval.

**Assumed, and sensitivity-tested:** gross margin rate, tested from 20 to
50 percent. And the fee a retailer charges for a display or a circular,
which appears nowhere in the data and is therefore handled as a
break-even rather than a guess.

## 2. What is actually being spent

| Mechanic | Events/yr | Units/yr | Discount given/yr |
|---|---|---|---|
| TPR only | 23,578 | 419,624 | $264,331 |
| Display only | 11,463 | 390,004 | $168,583 |
| Feature only | 6,946 | 238,387 | $235,969 |
| Feature + display | 7,805 | 488,471 | $524,147 |
| **Total** | | | **$1,193,030** |

Annual revenue across the four categories is $9.31m, so discounting runs
at **11.4 percent of gross**. That sits at the bottom of the published
range for trade spend as a share of revenue, which is a useful sanity
check: the number is in the right universe, and it excludes display and
circular fees, which would push it higher.

## 3. Unit economics: the number that decides the case

Cost per incremental unit is the observed discount divided by the
incremental units implied by the Stage 5 lift.

| Mechanic | Cost per incremental unit | Unit sells for | Verdict |
|---|---|---|---|
| **TPR only** | **$8.65** | **$2.66** | **Destroys value** |
| Display only | $1.45 | $2.88 | Viable |
| Feature + display | $2.12 | $3.39 | Viable |
| Feature only | $2.82 | $3.27 | Viable |

**A shelf-tag price cut costs $8.65 in discount to sell one more unit of a
product that retails for $2.66.** Three and a quarter times the selling
price, before any question of margin arises. No assumption is needed to
see this; both numbers come out of the file.

The comparison is also conservative in the right direction. A shelf tag
is free, so TPR's cost is fully observed. Display and feature carry a
retailer fee that is not in the data, so their costs above are
understated.

## 4. The uncomfortable finding: nothing here pays for its own discount

What lift would each mechanic need, just to recover the discount it gives
away, at a 35 percent gross margin?

| Mechanic | Lift needed | Lift delivered | Shortfall |
|---|---|---|---|
| TPR only | 72.9% | 7.8% | 9.3x |
| Display only | 61.0% | 42.3% | 1.4x |
| Feature only | 133.1% | 54.0% | 2.5x |
| Feature + display | 183.3% | 102.4% | 1.8x |

At 45 percent margin display closes to within 1.1x of break-even. At 25
percent, nothing is close.

**On the discount alone, no promotion mechanic in these four categories at
this retailer recovers its cost at a plausible gross margin.** That is
uncomfortable and it is what the data says. It is also consistent with
the published finding that most trade promotions fail to break even.

This reframes the recommendation. The question is not which mechanic pays.
It is which gives away the least price for the most volume, and whether
any of the giving-away is necessary at all.

## 5. The recommendation, quantified

**Convert TPR-only events into displays carrying no price cut.**

Stage 5 established that a display with no price reduction delivers +27.6
percent, against +7.9 percent for a price cut averaging 21.8 percent of
shelf price.

| | |
|---|---|
| TPR events per year | 23,578 |
| Baseline units, no promotion | 389,081 |
| Units today under TPR | 419,624 |
| Units if converted to display | 496,273 |
| **Extra units gained** | **76,649** |
| **Discount dollars released** | **$264,331** |
| Units revert to base price | $3.39 instead of $2.66 |

| Gross margin | Margin on extra units | Discount released | Total benefit | Break-even display fee |
|---|---|---|---|---|
| 20% | $52,008 | $264,331 | $316,339 | $13.42 |
| 25% | $65,010 | $264,331 | $329,341 | $13.97 |
| 30% | $78,012 | $264,331 | $342,343 | $14.52 |
| **35%** | **$91,014** | **$264,331** | **$355,345** | **$15.07** |
| 45% | $117,017 | $264,331 | $381,349 | $16.17 |
| 50% | $130,019 | $264,331 | $394,351 | $16.73 |

**Most of the benefit is not the extra volume. It is the discount you stop
giving away**, which is $264,331 of a $355,345 total at 35 percent margin,
or 74 percent of it. That is why the result barely moves across the margin
range, and why it survives the worst corner of both confidence intervals:
taking display at its lower bound of +25.4 percent and TPR at its upper
bound of +8.8 percent, the benefit is still **$341,208** at 35 percent
margin.

## 6. The condition the recommendation depends on

A display costs money and the data does not say how much. The break-even
is **$15.07 per store-product-week** at 35 percent margin.

A display in this data carries a median of 5 products from 3
manufacturers, about 1.76 products per manufacturer, so a flat fee billed
per manufacturer per store-week is shared across roughly that many
products. The break-even expressed that way is about **$26.50 per
manufacturer-store-week**.

Published fee structures split into two kinds, and the recommendation
lands differently under each:

- **Per-case display allowances**, commonly quoted at $0.25 to $0.75 per
  case. At 17.8 units per event and twelve units to a case, that is
  **$0.74 to $1.11 per event**. The recommendation passes by more than an
  order of magnitude.
- **Flat end-cap fees**, quoted anywhere from about $40 to $85 per store
  all-in, through $150 per store for a two-week placement, up to $500 to
  $2,500 per store per week for premium end caps. **At those rates the
  recommendation fails**, by roughly threefold at the low end and
  enormously at the high end.

Judgement, stated as judgement: these are 15-ounce pretzels, boxed cereal,
frozen pizza and mouthwash, selling at $2.66 to $3.39 a unit. Premium
end-cap programmes at hundreds of dollars per store-week are bought for
brand launches, not for everyday grocery staples. The per-case allowance
is the realistic structure here. But **this is the one number the business
must check against its own rate card before acting**, and the Excel model
makes it a single editable cell for exactly that reason.

## 7. What goes into the Excel model

Assumptions sheet, one input per cell, each with source and date:

1. Gross margin rate. Base 35 percent, scenario range 20 to 50 percent.
2. Display fee per store-product-week. Base left blank for the user, with
   the $15.07 break-even displayed beside it.
3. The four lift estimates from Stage 5, each with its confidence
   interval, switchable between central, low and high.
4. Units per case, base 12, since the per-case fee comparison depends on
   it.
5. A switch between the supplied base price and the derived reference
   price from Stage 3 R8.

Outputs: cost per incremental unit by mechanic, break-even lift by
mechanic, the conversion scenario, and a two-way sensitivity table of net
benefit against gross margin and display fee.
