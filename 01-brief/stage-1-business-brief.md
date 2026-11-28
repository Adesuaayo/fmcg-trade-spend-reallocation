# Stage 1: Business Brief

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Framing: trade marketing, with promotion profitability rather than sales
uplift as the decision currency.
Date: 2026-11-27

## 1. Business context

Trade spend is the money a manufacturer pays retailers to discount,
display and advertise its products. Industry estimates put it at roughly
15 to 25 percent of gross revenue for consumer goods manufacturers,
making it the second-largest line on the profit and loss account after
cost of goods sold. Estimates vary by source, from 11 percent to 30
percent, which is itself a sign of how loosely it is governed.

The uncomfortable part is the base rate. McKinsey's CPG practice puts the
share of trade promotions that fail to break even on gross margin at
about 72 percent once every cost is counted, and other published figures
sit between 59 and 72 percent depending on definition. So the default
state of a trade budget is that most of it does not pay for itself, and
the organisation usually cannot say which part.

The data is dunnhumby's "Breakfast at the Frat", a four-sheet workbook
(Glossary, store lookup, products lookup, transaction data): 524,950 weekly
observations at store, product and week grain, covering 156 consecutive
weeks from 14 January 2009 to 4 January 2012, across 77 stores in Texas (43),
Ohio (31), Kentucky (4) and Indiana (1), 55 products from 17
manufacturers, and four categories (bag snacks, cold cereal, frozen
pizza, oral hygiene) split into seven sub-categories. Stores carry a
price tier. 75 of the 77 stores have a determinate tier (Mainstream
43, Value 19, Upscale 15); two have none, because the lookup asserts
both Mainstream and Upscale for each of them.

Critically, it records the promotion mechanic, not just that a promotion
happened. Feature, display and temporary price reduction combine into
five mutually exclusive states: none, TPR only, display only, feature
only, and feature plus display. It also carries base price alongside
shelf price, so the discount given is directly computable rather than
inferred. Both halves of the trade spend question are therefore
measurable here, which is why this case is viable.

All figures in this case are in US dollars, because the data is a US
retailer's.

## 2. The decision

How does next year's trade budget split across promotion mechanics, by
category and by store tier?

The four fundable mechanics are:

1. Temporary price reduction alone.
2. In-store display alone.
3. Retailer feature (circular advertising) alone.
4. Feature and display together.

The budget is fixed, so this is a reallocation exercise, not a wish list.
Every recommendation must carry an expected return, and the final list
must be ordered.

The specific question underneath it: when a mechanic produces sales lift,
is that lift incremental, or is it base volume that would have sold
anyway, now sold at a discount?

## 3. Decision maker and audience

- **Primary:** Head of Trade Marketing, who owns the trade budget and
  negotiates the promotional calendar with the retailer.
- **Secondary:** Commercial Finance, who owns the margin consequence and
  will challenge any assumed gross margin rate.
- **Secondary:** National Account Manager, who has to take the resulting
  plan into the joint business plan negotiation.

The data is a retailer's own point of sale, which is the form a
manufacturer receives as syndicated scanner data. The analysis is written
from the manufacturer's side, because trade spend is the manufacturer's
money.

## 4. Decision deadline

Recommendation required before the annual joint business plan is
negotiated with the retailer, with quarterly phasing agreed at the same
time. Once the calendar is signed, the mechanic mix is locked for the
year.

## 5. Cost of getting it wrong

Three failure modes, and the third is the one that persists.

- **Funding mechanics that do not pay.** Given the published base rate,
  this is the expected outcome rather than the exception.
- **Under-funding mechanics that do pay**, because they look expensive
  per event while being cheap per incremental unit.
- **Measuring the wrong thing.** Judging a promotion by sales uplift
  rather than by margin is the error that makes the first two
  self-perpetuating. A deep discount nearly always moves volume. The
  question is whether it moved enough incremental volume to cover the
  discount handed to everyone who would have bought at full price.

A plan that confuses uplift with return produces all three at once. That
is the specific error this analysis exists to prevent.

## 6. Questions that follow from the decision

1. What is the baseline, per store, product and week, in the absence of
   any promotion?
2. What lift does each of the five promotion states produce over that
   baseline, and at what average discount depth?
3. What does a unit of incremental volume cost under each mechanic?
4. How much of promoted volume is genuinely incremental, and how much is
   base volume subsidised?
5. Does the ranking of mechanics change by category, and by store price
   tier?
6. Is there a post-promotion dip, and does pulling demand forward cancel
   the gain?
7. Does promoting one product cannibalise the others in the same category,
   store and week?
8. What is price elasticity by category, and does everyday shelf price
   carry more leverage than promotion?
9. Ranked by return, where does next year's budget go?

## 7. Hypotheses to test

H₀1: Unit sales lift does not differ across the five promotion states
once product, store and week are accounted for.
H₀2: The discount depth required to achieve a given lift is the same
across mechanics.
H₀3: Promotion lift does not differ across store price tiers.
H₀4: A promoted week is not followed by depressed sales in the following
weeks for the same store-product series.
H₀5: Promoting one product has no effect on sales of other products in
the same category, store and week.
H₀6: Price elasticity does not differ across the four categories.

Planned tests: fixed-effects panel regression of log units on the
promotion state with store-product and week effects, so that permanently
strong products and seasonal weeks cannot masquerade as promotion
response; log-log price elasticity estimated per category; an event study
around promotion weeks for H₀4; and a within store-week category
regression for H₀5.

**The identification problem, stated up front.** Promotions are not
randomly assigned. Retailers promote what they expect to sell, and
manufacturers fund promotions on products they expect to move. That is
selection into treatment, the same family of problem as the reminder
confound in Case 2, and no amount of regression fully removes it. Fixed
effects absorb persistent differences between products and stores, and
week effects absorb seasonality, but anticipation of demand remains. The
honest output is therefore a ranking of mechanics with the residual bias
named, plus a break-even threshold for the decision, not a clean causal
effect. **Confirmed at Stage 2: the cleaner comparison exists, but only for two
of the four mechanics.** The same product is promoted in some stores and
not others in the same week in 5,883 of 8,304 product-week cells, 71.9
percent of all rows. That supports a within product-week cross-store
estimate for temporary price reduction (3,924 usable cells) and for
display (4,500). It does not support one for feature: a circular runs
chain-wide, with median store coverage of 100 percent against 6 percent
for display, leaving only 198 usable cells. So feature and feature plus
display are identified only across time, where selection and seasonality
bite hardest, and their estimates carry wider uncertainty and a stated
caveat. That asymmetry is a finding about how the retailer executes, not
just a nuisance, and it belongs in the report.

## 8. Success metrics

| Metric | Why it matters | Owner |
|---|---|---|
| Incremental units per promotion event | Lift net of baseline, not gross sales | Trade Marketing |
| Discount given per incremental unit (USD) | The price of buying one extra unit | Trade Marketing |
| Trade spend return ratio | Incremental margin over promotion cost | Commercial Finance |
| Share of promoted volume that is incremental | Exposes subsidised base volume | Commercial Finance |
| Post-promotion decay over four weeks | Whether the gain is real or borrowed | Trade Marketing |
| Share of volume sold on promotion | Dependency on discounting | Head of Trade Marketing |
| Within-category cannibalisation rate | Whether lift is stolen from own portfolio | Trade Marketing |

## 9. Scope

**In scope:** all 524,950 transaction rows after cleaning, across four
categories, 77 stores and 156 weeks. Unit of analysis: the store-product
week, with category and store-tier aggregations above it.

**Out of scope and why:**
- The three products present in the product lookup but absent from
  transactions.
- Shopper-level analysis. There is no household identifier, so switching,
  loyalty and repeat behaviour cannot be observed.
- Cross-retailer comparison. One chain only.
- Competitive response outside these four categories.
- Any claim about current market conditions. The data ends in 2012.

## 10. Limitations to carry through to the report

1. **There is no cost of goods in the data**, so true gross margin cannot
   be computed. The money answer runs on an assumed gross margin rate held
   in one labelled cell on the Assumptions sheet, varied across a
   sensitivity range. Every conclusion is worded accordingly. This is the
   single largest assumption in the case and it is declared, not buried.
2. **Feature and display are flags, not spend.** The fee actually paid for
   a display or a circular slot is not in the data, so mechanic cost is
   also an assumption on the Assumptions sheet, benchmarked and
   sensitivity-tested.
3. **Provenance.** dunnhumby publishes this as a representation of real
   retail data rather than raw client data, and does not say how it was
   produced. The README will say so plainly.
4. **Known data defects**, from an independent audit of the same file,
   to be confirmed at Stage 2 and logged at Stage 3: 2,309 rows where
   visits exceed units, which is impossible; 6,047 rows where shelf price
   exceeds base price, 996 of them by more than 10 percent; 23 missing
   prices; 185 missing base prices; one price of zero; 24 rows with zero
   spend; two store records duplicated with conflicting price tiers
   (stores 4503 Rockwall and 17627 Flower Mound, each appearing twice,
   identical in every field except the tier, which reads Mainstream on one
   row and Upscale on the other). The column headers sit on row 2, with a title
   on row 1, which will break a naive import. Confirmed at Stage 2 against
   the actual workbook.
5. **The panel is 86.1 percent dense**, 524,950 rows against 609,804
   possible store-product weeks (156 weeks by 3,909 store-product
   series). A missing row is not a zero-sales week
   and must not be filled as one without a stated rule.
6. **Selection into treatment**, as set out in section 7.
7. **Vintage and geography.** 2009 to 2012, four categories, one US
   retailer. Not current, and not Nigeria.

## 11. Transfer to a distributor-led market

The case closes with a section applying the method where this data type
does not exist, because that is the market most readers of this portfolio
operate in.

Modern trade is a minority channel in Nigeria. Published estimates put
traditional trade between 65 and 98 percent of FMCG volume depending on
source and definition, with a recent securities research estimate at 77
percent traditional against about 9 percent modern. The practical
consequence is that sell-out is invisible once the truck leaves the
depot, so no weekly store-product panel with mechanic flags exists.

The section maps each step onto that reality: sell-in to the distributor
against secondary sales out of the distributor, bonus and rebate schemes
in place of temporary price reductions, point of sale materials and van
sales activation in place of feature and display, distributor claims in
place of retailer billbacks, and what would have to be instrumented to
run this analysis on a Nigerian route to market at all.

This is written as analysis, not as an apology for the dataset.

## 12. Definition of done

Stage 8 recommendations ranked by expected return, each with cost, effort,
owner and a verification metric, supported by an Excel trade spend model
built to the project Excel standards with scenario switching on the gross
margin and mechanic cost assumptions, a Power BI dashboard built for the
Head of Trade Marketing, a one-page executive summary, the transfer
section in section 11, and the interview pack.
