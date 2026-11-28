# Stage 5: Core analysis

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Date: 2026-11-27
Scripts: `python/05_core.py`, `05b_core.py`, `05c_core.py`, `05d_core.py`,
`05e_core.py`. 517,106 rows with a full lead and lag structure.
Standard errors clustered on the store-product series throughout.

---

## 1. The design, and why it changed twice

The question is causal: what does each mechanic do to volume. The data is
observational, so the design is the analysis.

**Attempt 1, no controls.** Display looked worth +113 percent, feature
plus display +352 percent. Discarded: this is the Stage 4 picture, which
confuses the mechanic with which products get promoted.

**Attempt 2, product-week and store fixed effects.** Comparing stores
against each other inside the same product-week removes seasonality,
national advertising, and anything else common to a product in a week.
Display fell to +52.9 percent and TPR collapsed to +1.4 percent, not
significant. That looked like the answer.

**It failed a placebo test.** If the retailer's choice of where to put a
display were unrelated to a store's demand, then *next* week's display
could not predict *this* week's sales. It did: **+12.6 percent, p < 0.001**.
A display next week cannot raise sales today, so that coefficient is
measuring selection, and the +52.9 percent was inflated by it.

**Attempt 3, the corrected design: product-week and series fixed
effects.** Replacing the store effect with a store-product effect absorbs
persistently strong store-product combinations, which is what the lead
was detecting. The placebo shrank by roughly half, from +12.6 to **+6.6
percent**.

**It did not reach zero, and I am not going to pretend otherwise.**
Residual selection remains, and its direction is known: it **inflates
display** (lead +6.6 percent) and **deflates TPR** (lead −2.9 percent).
So the true gap between them is narrower than the headline numbers.

## 2. Headline estimates

Corrected design, product-week and series fixed effects. Effect on units
sold against the same store-product in an un-promoted week of the same
product-week.

| Mechanic | Lift | 95% CI | Mean discount given |
|---|---|---|---|
| TPR only | **+7.9%** | +7.0 to +8.8 | 21.8% |
| Display only | **+42.3%** | +40.2 to +44.5 | 12.3% |
| Feature only | **+54.0%** | +50.6 to +57.5 | 22.9% |
| Feature + display | **+102.4%** | +97.8 to +107.2 | 25.2% |

Note how far these are from the uncontrolled figures: feature plus display
falls from +352 percent to +102 percent, display from +113 to +42. **Two
thirds of the apparent effect of promotion in this data is selection.**

Feature and feature plus display carry an additional caveat established
in Stage 2: circulars run chain-wide, so only 198 and 181 product-week
cells contain both arms. Their estimates lean on across-time comparison
and should be treated as indicative.

## 3. The finding that survives everything

Strip the price cut out and compare like with like.

| | Lift | Price given away |
|---|---|---|
| Display with **no price cut at all** | **+27.6%** [+25.4, +29.8] | **0.0%** |
| TPR, the price cut alone | +7.9% [+7.0, +8.8] | 21.8% |

**A display with no discount produces roughly three and a half times the
lift of a price cut averaging 21.8 percent of shelf price, and costs
nothing in margin.**

This is the most robust result in the case, because it does not depend on
modelling the discount at all. It compares a zero-cost intervention
against an expensive one on the same outcome under the same design.

Feature plus display with no price cut reaches +68.2 percent. Feature with
no price cut manages only +10.5 percent, against +54.0 percent with one,
so **feature earns most of its keep from the discount that accompanies it,
whereas display does not**. That distinction is the core of the budget
recommendation.

## 4. Price elasticity, and one category where it cannot be trusted

Estimated on un-promoted rows only, so the variation is everyday pricing
rather than promotion.

| Category | Elasticity | Reading |
|---|---|---|
| Frozen pizza | **−2.16** | Highly elastic |
| Cold cereal | **−1.47** | Elastic |
| Oral hygiene | **−0.93** | Close to unit elastic |
| Bag snacks | **+0.23** | **Not credibly identified. Not used.** |
| All categories | −0.91 | |

A positive price elasticity is economically implausible, so the bag snacks
figure is a specification failure, not a finding. It is not a sample-size
or price-variation problem: bag snacks has a median within-cell spread of
log price of 0.0346 across 7 distinct prices, essentially the same as oral
hygiene (0.0348 across 5), which estimates sensibly at −0.93. The likely
cause is store-level demand moving with price in a way the fixed effects
do not absorb. **Bag snacks is therefore excluded from every elasticity
conclusion, and that exclusion is stated rather than quietly dropped.**

Where elasticity is identified, it matters: at −2.16, frozen pizza gets
more volume from an everyday price change than from most promotion
mechanics, which is a different lever from the one this case is about and
belongs in the recommendations as such.

## 5. Cannibalisation: Stage 4 was wrong, and the design is why

Stage 4 found, descriptively, that un-promoted items sold 1.6 percentage
points worse when something else in their category was promoted, and
called it cannibalisation.

Under the corrected design the sign reverses. Each additional promoted
item in the same category, store and week is associated with
**+1.11 percent [+0.51, +1.71] on the un-promoted items**, p = 0.0003.

With a mean of 3.27 other promoted items when anything is promoted, that
is a category halo of roughly 3.6 percent, not a cannibalisation cost.
Promoting a category appears to bring traffic to the whole of it.

The descriptive finding was comparing different stores. The corrected one
compares the same store-product against itself. **The money model must
therefore not subtract a cannibalisation charge**, which Stage 4 had
instructed it to do.

## 6. Assumptions

1. Log units is the outcome, so effects are proportional. The five rows
   with zero units are excluded (Stage 3, R10).
2. Product-week fixed effects assume anything common to a product in a
   week (national advertising, competitor action, seasonality, supply)
   hits all stores equally.
3. Series fixed effects assume a store-product's baseline is stable across
   156 weeks apart from what the model captures.
4. Standard errors are clustered on the store-product series, which
   assumes independence across series within a product-week. With
   chain-wide features that assumption is weakest exactly where the
   feature estimates are weakest.
5. Discount depth is computed from the supplied `BASE_PRICE`. Re-running
   on the derived reference price from Stage 3 R8 moves display from
   +42.3 to +48.2 percent and leaves the ranking unchanged.

## 7. What would falsify this

Stated before Stage 6 builds money on top of it.

1. **The placebo not closing.** The display lead is still +6.6 percent. If
   a better design drove the contemporaneous effect down toward that
   number, the display finding would be mostly selection. The zero-discount
   result in section 3 is the part least exposed to this.
2. **Anticipation by shoppers.** If customers learn a display is coming,
   the lead coefficient is a real effect rather than bias, and the
   correction in section 1 is wrong. There is no loyalty or advertising
   data here to test it.
3. **Display as a proxy for stock.** If displays are built when extra
   stock arrives, the effect is availability, not visibility. The data
   records no inventory, so this cannot be ruled out, and it is the single
   most plausible alternative explanation for section 3.
4. **The bag snacks elasticity.** If the contamination that produces a
   positive elasticity there is present in the other categories at smaller
   magnitude, every elasticity here is biased toward zero.
5. **Feature estimates.** With 198 usable both-arm cells, a different
   chain with store-level features could easily produce a different
   ranking between feature and display.

## 8. What Stage 6 inherits

- Use **+7.9 percent for TPR, +42.3 percent for display, +54.0 percent for
  feature, +102.4 percent for feature plus display**, each with its
  confidence interval carried into the sensitivity range.
- Use **+27.6 percent for display with no price cut** as the central case
  for the reallocation recommendation, because it is the least contested
  number in the analysis.
- Apply a **+1.1 percent per item category halo**, not a cannibalisation
  charge.
- Exclude bag snacks from elasticity-based conclusions.
- Carry the residual selection bias as an explicit downward adjustment on
  display and an upward one on TPR in the sensitivity table.
