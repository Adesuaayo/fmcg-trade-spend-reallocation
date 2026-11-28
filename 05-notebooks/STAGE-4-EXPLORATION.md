# Stage 4: Exploration

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Date: 2026-11-27
Produced by `python/04_explore.py` and `python/04b_explore.py` against
`mart_panel` where `model_eligible`, 524,913 rows.

**Everything below is descriptive.** Each figure is computed within
store-product series, so it already removes permanent differences between
products and stores. It does not remove the retailer's choice of which
product gets which mechanic in which week. That is Stage 5's job, and
nothing here should be quoted as a treatment effect.

Lift is expressed relative to each series' own mean units in its
un-promoted weeks.

---

## F1. Volume is extremely concentrated

Units per store-product-week: mean 19.6, median 10, 90th percentile 45,
maximum 1,800. Skew 6.8. **The top 10 percent of rows carry 43 percent of
all units sold.**

Consequence for Stage 5: means will be dragged by the tail, so medians and
log transforms are the default, and any money figure must be built from
totals rather than from an average row.

## F2. The four categories are not comparable in size

| Category | Median units per store-week | Total units |
|---|---|---|
| Cold cereal | 24 | 5,827,381 |
| Bag snacks | 12 | 2,601,453 |
| Frozen pizza | 8 | 1,343,187 |
| Oral hygiene | 3 | 521,210 |

Cold cereal is 11 times oral hygiene by volume. Any budget conclusion
stated across categories must be weighted, or it will be a conclusion
about cereal wearing a general label.

## F3. Demand is mildly seasonal and slowly declining

Strongest month February at 21.9 mean units per row, weakest October at
18.0, a ratio of only 1.22. Total weekly units fall 5.6 percent comparing
the first 13 weeks to the last 13. Annual totals: 3.27m in 2009, 3.61m in
2010, 3.35m in 2011. The 2012 figure covers one week only.

Seasonality is therefore real but small, which means week fixed effects
will absorb it cheaply in Stage 5 rather than requiring explicit
modelling.

## F4. The retailer cut promotion by a third during the window

Share of rows promoted: **32.5 percent in the first 13 weeks, 22.6 percent
in the last 13.**

This is the single most important contextual fact in the exploration. Any
across-time comparison of promoted against un-promoted volume will
conflate the mechanic with a structural change in how much the retailer
promoted at all. It is a direct argument for the within product-week
cross-store design identified in Stage 2, and against time-series
comparison.

## F5. The mechanics separate sharply, and not in proportion to what they cost

| Mechanic | Rows | Median lift | Mean discount | Lift per 10pp of discount |
|---|---|---|---|---|
| TPR only | 70,733 | 1.185 | 21.8% | 0.085 |
| Display only | 34,388 | 1.545 | 12.3% | 0.442 |
| Feature only | 20,837 | 2.126 | 22.9% | 0.492 |
| Feature + display | 23,414 | 3.582 | 25.2% | 1.024 |

Read the last column. **Per ten percentage points of discount given,
display returns roughly five times what a price cut alone returns**, and
feature plus display returns twelve times.

Now read the first column. **The least efficient mechanic is the most
used.** TPR alone accounts for 70,733 rows, more than display and feature
only combined.

If this survives Stage 5, it is the case. It is also exactly the finding
selection bias would manufacture if the retailer put price cuts on
slow-moving products and displays on ones it expected to move, which is
why it must survive Stage 5 before anyone acts on it.

## F6. A display with no price cut matches a 21.8 percent price cut

14,448 promoted rows, 9.7 percent of all promoted rows, carry no price
reduction at all. They isolate visibility from discounting.

| | Rows | Median lift | Mean discount |
|---|---|---|---|
| TPR only | 70,733 | 1.185 | 21.8% |
| Display only, no discount | 12,804 | 1.186 | 0.0% |

**Mann-Whitney p = 0.69.** The two distributions are statistically
indistinguishable. One of them gives away 21.8 percent of price and the
other gives away nothing.

Feature with no discount does better still, median lift 1.373 on 1,118
rows, and feature plus display with no discount reaches 2.262 on 526 rows.

This is the sharpest single comparison available in the data, and it is
the one a trade marketer would act on first.

## F7. Category changes the answer. Store tier barely does

Median lift by category:

| Category | TPR only | Display only | Feature only | Feature + display |
|---|---|---|---|---|
| Bag snacks | 1.08 | 1.38 | 1.65 | 2.74 |
| Cold cereal | 1.20 | 2.06 | 2.07 | 4.13 |
| Frozen pizza | 1.36 | 2.24 | 2.33 | 3.44 |
| Oral hygiene | 1.25 | 1.36 | 2.10 | 2.76 |

Median lift by tier, with the two undetermined stores excluded:

| Tier | TPR only | Display only | Feature only | Feature + display |
|---|---|---|---|---|
| Mainstream | 1.18 | 1.53 | 2.24 | 3.74 |
| Upscale | 1.19 | 1.53 | 2.00 | 3.18 |
| Value | 1.18 | 1.65 | 2.02 | 3.68 |

Across categories, feature plus display ranges from 2.74 to 4.13. Across
tiers it ranges from 3.18 to 3.74. **The budget should be split by
category and mechanic, not by store tier**, and the recommendation should
say so rather than producing a tier split nobody needs.

The one tier signal worth a sentence: Upscale responds least to feature
and to feature plus display.

## F8. There is no pull-forward dip

If promotions merely moved demand forward, the week after a promotion
would be depressed. It is not.

| Un-promoted week | Rows | Median lift |
|---|---|---|
| Following a promoted week | 45,705 | 0.954 |
| Following an un-promoted week | 327,434 | 0.944 |
| Two weeks after a promotion | - | 0.931 |

Mann-Whitney p = 4.1e-07, and the direction is **higher** after a
promotion, not lower.

**Read that p-value carefully.** At 373,000 rows almost any difference
reaches significance. The effect here is one percentage point of
baseline. The honest statement is that there is no evidence of a material
dip, and a hint of small positive carryover, not that carryover is proven.

Consequence: lift measured in the promoted week does not need to be
discounted for borrowed demand, which materially simplifies the money
model.

## F9. Cannibalisation is real, modest and graded

Looking only at un-promoted products, in a category, store and week where
something else was promoted:

| Other items promoted in the same category, store and week | Rows | Median lift |
|---|---|---|
| 0 | 55,142 | 0.960 |
| 1 | 53,313 | 0.961 |
| 2 | 66,599 | 0.948 |
| 3 | 80,002 | 0.933 |
| 4 or more | 120,474 | 0.938 |

Overall, un-promoted items run at 0.943 when something else in the
category is promoted against 0.960 when nothing is, p = 3.3e-22.

The effect is about 2.8 percentage points of baseline between one other
promoted item and three. Small per item, but it applies to every
un-promoted product in the category, so gross lift overstates net
category gain and the money model must subtract it.

## F10. What Stage 5 has to establish

1. Whether F5 and F6 survive the within product-week cross-store design,
   or whether they are the retailer's selection showing through. This is
   the whole case.
2. Separate estimates for TPR and display, where that design is strong
   (3,924 and 4,500 usable cells), from feature and feature plus display,
   where it is weak (198 and 181) because circulars run chain-wide.
3. Price elasticity per category, to test whether everyday price carries
   more leverage than promotion.
4. Net category effect after the cannibalisation in F9.
5. Every money figure re-run on the derived reference price from Stage 3
   rule R8, since the supplied base price understates discount depth by
   about one percentage point.
