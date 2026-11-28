# Reallocating FMCG trade spend across promotion mechanics

**A shelf-tag price cut costs $8.65 in discount to sell one more unit of a
product that retails for $2.66. A display with no price cut delivers three
and a half times the lift, and costs nothing in margin. Converting one to
the other is worth about $355,000 a year.**

**Stack:** SQL (DuckDB) · Python (pandas, pyfixest, statsmodels) · Excel ·
Power BI

![Dashboard page 1](07-dashboard/export/dashboard-page-1.png)

---

## The problem

Trade spend is the money a manufacturer pays retailers to discount,
display and advertise its products. Published estimates put it at 15 to 25
percent of gross revenue, the second largest line on a consumer goods P&L
after cost of goods. McKinsey's CPG practice puts the share of trade
promotions that fail to break even at about 72 percent.

So the default state of a trade budget is that most of it does not pay for
itself, and the organisation usually cannot say which part.

The Head of Trade Marketing has to decide where next year's budget goes
across four fundable mechanics: a temporary price reduction, an in-store
display, a retailer circular feature, or feature and display together.

## The data

dunnhumby's "Breakfast at the Frat": **524,950 store-product-weeks**, 156
consecutive weeks from 14 January 2009 to 4 January 2012, 77 stores across
Texas, Ohio, Kentucky and Indiana, 55 products from 17 manufacturers in
four categories.

It records the promotion **mechanic**, not just that a promotion happened,
and it carries base price alongside shelf price, so **every discount
dollar is observed rather than modelled**.

dunnhumby publishes this as a representation of real retail data rather
than raw client data. Their terms do not permit redistribution, so the
workbook is not in this repository. `python/build_warehouse.py` rebuilds
everything from it.

## What the analysis found

**Two thirds of the apparent effect of promotion is selection.** Uncontrolled,
feature plus display looks worth +352 percent. Comparing stores against
each other inside the same product-week and the same store-product
history, it is +102 percent.

| Mechanic | Lift | 95% CI | Discount given | Cost per incremental unit | Unit sells for |
|---|---|---|---|---|---|
| TPR only | +7.9% | +7.0 to +8.8 | 21.8% | **$8.65** | **$2.66** |
| Display only | +42.3% | +40.2 to +44.5 | 12.3% | $1.45 | $2.88 |
| Feature only | +54.0% | +50.6 to +57.5 | 22.9% | $2.82 | $3.27 |
| Feature + display | +102.4% | +97.8 to +107.2 | 25.2% | $2.12 | $3.39 |

**The cleanest comparison in the data**, because it needs no model of the
discount at all:

| | Lift | Price given away |
|---|---|---|
| Display with **no price cut** | **+27.6%** | **0.0%** |
| TPR, the price cut alone | +7.9% | 21.8% |

**At a 35 percent gross margin, not one mechanic recovers its own
discount.** TPR needs a 72.9 percent lift and delivers 7.8. Display, the
best of the four, needs 61.0 and delivers 42.3.

## The recommendation

Convert the 23,578 annual price-cut events into displays carrying no
discount. Extra units **+76,649**, discount released **$264,331**, total
benefit **$355,345**. Seventy-four percent of that is money not given
away rather than extra volume, which is why it barely moves across a 20 to
50 percent margin range and survives the worst corner of both confidence
intervals at $341,208.

It pays while a display costs under **$15.07 per store-product-week**.
Published per-case allowances of $0.25 to $0.75 clear that by more than
tenfold; flat end-cap fees do not. That is the one number the data cannot
supply, and it is a single editable cell in the Excel model.

[Full ranked recommendations](08-report/STAGE-8-RECOMMENDATIONS.md) ·
[One-page executive summary](08-report/EXECUTIVE-SUMMARY.md)

## How the estimates were identified, and where it failed

The design changed twice, and the second time because it failed a test I
ran on it.

1. **No controls.** Display looked worth +113 percent.
2. **Product-week and store fixed effects.** Display fell to +53 percent,
   TPR collapsed to +1.4 percent and not significant. This looked like the
   answer.
3. **A placebo test killed it.** Next week's display predicted **+12.6
   percent** of this week's sales. A display next week cannot raise sales
   today, so that coefficient was measuring the retailer putting displays
   where demand already was.
4. **Product-week and store-product fixed effects.** The placebo halved to
   **+6.6 percent**.

**It never reached zero.** Residual selection remains, it inflates display
and deflates TPR, and the true gap between them is narrower than the
headline figures. The zero-discount comparison above is the part least
exposed to it, which is why the recommendation rests on that rather than
on the full estimates.

## The dashboard

Five pages built for the Head of Trade Marketing, with what-if sliders on
gross margin and display fee.
[PDF](07-dashboard/export/trade-spend-dashboard.pdf)

| | |
|---|---|
| ![Page 2](07-dashboard/export/dashboard-page-2.png) | ![Page 3](07-dashboard/export/dashboard-page-3.png) |
| ![Page 4](07-dashboard/export/dashboard-page-4.png) | ![Page 5](07-dashboard/export/dashboard-page-5.png) |

## Limitations

1. **No cost of goods in the data.** Gross margin is an assumption, tested
   from 20 to 50 percent. The largest single assumption in the case.
2. **No display or circular fee.** Handled as a break-even, not a guess.
3. **The placebo does not close**, as above.
4. **Circulars run chain-wide**, leaving only 198 product-weeks with both
   a featured and a non-featured store, so feature estimates are
   indicative.
5. **Bag snacks price elasticity returns +0.23**, which is economically
   impossible. That category is excluded from every elasticity conclusion
   rather than reported with a caveat.
6. **Two stores carry contradictory price-tier labels** and are excluded
   from tier conclusions only. The reasoning and the rejected alternatives
   are in the Stage 2 document.
7. **2009 to 2012, one US retailer, four categories.** Not current.

The most plausible rival explanation for the headline is that displays get
built when extra stock arrives, making the effect availability rather than
visibility. There is no inventory field, so this data cannot rule it out.

## Repository map

```
01-brief/          Stage 1 business brief
02-data-raw/       Stage 2 data dictionary (the workbook itself is gitignored)
03-data-clean/     Stage 3 cleaning log; the DuckDB warehouse is gitignored
04-sql/            Staging layer: every cleaning rule, as SQL
05-notebooks/      Stages 4, 5 and 6: exploration, core analysis, quantification
06-excel/          Trade spend model, 6 sheets, 126 formulas, scenario switching
07-dashboard/      Power BI theme, build guide, data exports, mockups, PDF and PNGs
08-report/         Executive summary and ranked recommendations
python/            The pipeline, end to end
```

## Reproducing it

1. Download `dunnhumby - Breakfast at the Frat.xlsx` from dunnhumby Source
   Files.
2. `pip install duckdb pandas pyfixest openpyxl matplotlib pyarrow`
3. `python python/build_warehouse.py "<path to the workbook>"`
4. Then `04_explore.py`, `05_core.py`, `06_quantify.py`,
   `07_build_excel.py`, `08_export_pbi.py` in order.

Every count in the cleaning log is emitted to
`03-data-clean/pipeline_counts.json` on each run, so the log is
reproducible rather than transcribed.

## Data provenance note

Figures that look like they should match across documents sometimes differ
by a few rows, and the reason is always stated where it matters. One
example: promotion events per year is 49,791 on the dashboard because the
37 rows excluded from modelling are removed before annualising.
