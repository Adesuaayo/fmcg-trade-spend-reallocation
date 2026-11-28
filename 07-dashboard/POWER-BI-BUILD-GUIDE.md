# Power BI build guide

**Case 3: Reallocating FMCG trade spend across promotion mechanics**
Five pages, 1920 x 1080. Every placement is given in pixels. Every measure
is given in full. Build in the order written.

Mockups to build against are in `design/`. Data is in `data/`. Theme is
`trade-spend-theme.json`.

> **Quirks from the last build, already handled below.** Your Power BI has
> no Height/Width boxes under Canvas settings, only a Size dropdown, so
> Part 0 uses the preset. Your Format dropdown has no Custom option, so
> every formatted string uses a FORMAT() label measure. Cards have only
> two text slots and both render above the number, so sub-lines use a
> separate text box. Sort-by columns come from the CSV, never from DAX,
> to avoid circular dependency.

---

## Part 0. Setup, before anything else

1. **File → Options and settings → Options → Preview features**: nothing
   needs enabling. Close.
2. New file. **View → Themes → Browse for themes** →
   `trade-spend-theme.json`. The canvas should turn off-white.
3. **View → Page view → Actual size.**
4. In the Visualizations pane with nothing selected, open **Format your
   report page → Canvas settings → Size → 1920 x 1080 (Full HD)**.
   If you cannot see the Size dropdown, click an empty part of the canvas
   first so no visual is selected.
5. Rename the page tab to `1 Where the money goes`. Right-click the tab →
   Rename page.
6. Repeat steps 4 and 5 for four more pages:
   `2 What each mechanic does`, `3 Cost of a unit`, `4 The recommendation`,
   `5 Method and limits`. **Set the canvas size on every page.** It does
   not inherit.

---

## Part 1. Load and model

### 1.1 Load

**Home → Get data → Text/CSV**, once per file, from `07-dashboard/data/`:

| File | Table name after load |
|---|---|
| `fct_weekly.csv` | fct_weekly |
| `dim_mechanic.csv` | dim_mechanic |
| `dim_product.csv` | dim_product |
| `stat_breakeven.csv` | stat_breakeven |
| `stat_scenario.csv` | stat_scenario |
| `stat_elasticity.csv` | stat_elasticity |

For each, click **Transform Data** rather than Load, confirm the first row
is used as headers, then **Close & Apply**.

### 1.2 Check the column types

In Power Query, before Close & Apply, set these explicitly. Power BI
guesses wrong on percentages often enough to be worth doing by hand.

- `fct_weekly[week_end_date]` → Date
- `fct_weekly[units]`, `[events]`, `[households]` → Whole Number
- `fct_weekly[revenue]`, `[discount]` → Decimal Number
- `dim_mechanic[lift]`, `[lift_lo]`, `[lift_hi]`, `[lift_naive]`,
  `[avg_discount_pct]` → Decimal Number
- `stat_breakeven[gross_margin]`, `[lift_needed]`, `[lift_delivered]` →
  Decimal Number

### 1.3 Relationships

**Build the category dimension first.** `dim_product` is at product grain
and `fct_weekly` is at week-category-tier-mechanic grain, so the category
column repeats in both. Neither can sit on the "one" side of a
relationship, and trying to join them directly fails with "contains a
duplicate value". They both need a dimension between them.

**Modeling → New table**:

```
dim_category = DISTINCT ( dim_product[category] )
```

That returns a four-row table with one unique `category` column.

**Model view.** Power BI will have auto-detected some relationships.
Delete every one it created, then build exactly these five by dragging.
All are **Many to one (\*:1)** with **Single** cross-filter direction.

| From (many side) | To (one side) |
|---|---|
| fct_weekly[mechanic] | dim_mechanic[mechanic] |
| stat_breakeven[mechanic] | dim_mechanic[mechanic] |
| fct_weekly[category] | dim_category[category] |
| stat_elasticity[category] | dim_category[category] |
| dim_product[category] | dim_category[category] |

There is **no direct relationship between `fct_weekly` and
`dim_product`**. The last row above is what lets the product table still
be filtered by category.

If a dialog shows the "duplicate value" error, you have the two tables the
wrong way round or you are joining two many-side tables. Check that the
**To table** is a dimension with one row per key.

### 1.4 Sort order

Select `dim_mechanic[mechanic]` → **Column tools → Sort by column →
mechanic_sort**. Do the same for `fct_weekly[mechanic]` → `mechanic_sort`.

Do not build a sort column in DAX. Deriving a sort column from the column
it sorts creates a circular dependency, which is what broke the decile
axis on the last case.

### 1.5 A measures table

**Home → Enter data**, one column named `x`, one blank row, table name
`_Measures`. Load. Then right-click the `x` column → Hide. Every measure
below goes in this table. Drag it to the top of the Fields pane.

---

## Part 2. Measures

Create each with **Modeling → New measure**. Set the format on each one
immediately, using the Format dropdown in Measure tools.

### 2.1 Core

```
Total Units = SUM ( fct_weekly[units] )
```
Format: Whole number, comma separator.

```
Total Revenue = SUM ( fct_weekly[revenue] )
```
Format: Currency, $ English (United States), 0 decimals.

```
Total Discount = SUM ( fct_weekly[discount] )
```
Format: Currency, 0 decimals.

```
Promotion Events =
CALCULATE ( SUM ( fct_weekly[events] ), fct_weekly[mechanic] <> "No promotion" )
```
Format: Whole number.

```
Discount Share of Gross =
DIVIDE ( [Total Discount], [Total Revenue] + [Total Discount] )
```
Format: Percentage, 1 decimal.

```
Promoted Week Share =
DIVIDE (
    CALCULATE ( SUM ( fct_weekly[events] ), fct_weekly[mechanic] <> "No promotion" ),
    SUM ( fct_weekly[events] )
)
```
Format: Percentage, 1 decimal.

### 2.2 Annualised

The data covers exactly three years, so annualising is a constant divide.
Keep it as a measure rather than hardcoding 3 anywhere else.

```
Years In Data = 3
```

```
Revenue Per Year = DIVIDE ( [Total Revenue], [Years In Data] )
```
Format: Currency, 0 decimals.

```
Discount Per Year = DIVIDE ( [Total Discount], [Years In Data] )
```
Format: Currency, 0 decimals.

```
Units Per Year = DIVIDE ( [Total Units], [Years In Data] )
```
Format: Whole number.

```
Events Per Year = DIVIDE ( [Promotion Events], [Years In Data] )
```
Format: Whole number.

### 2.3 Label measures

Your Format dropdown has no Custom option, so anything needing a suffix or
a forced sign is built as text.

```
Revenue Label M = "$" & FORMAT ( [Revenue Per Year] / 1000000, "0.00" ) & "m"
```

```
Discount Label M = "$" & FORMAT ( [Discount Per Year] / 1000000, "0.00" ) & "m"
```

```
Discount Label K = "$" & FORMAT ( [Discount Per Year] / 1000, "#,##0" ) & "k"
```

```
Lift Label =
VAR v = SELECTEDVALUE ( dim_mechanic[lift] )
RETURN IF ( ISBLANK ( v ), "", "+" & FORMAT ( v * 100, "0.0" ) & "%" )
```

```
Lift CI Label =
VAR lo = SELECTEDVALUE ( dim_mechanic[lift_lo] )
VAR hi = SELECTEDVALUE ( dim_mechanic[lift_hi] )
RETURN IF ( ISBLANK ( lo ), "",
    "[" & FORMAT ( lo * 100, "0.1" ) & ", " & FORMAT ( hi * 100, "0.1" ) & "]" )
```

```
Shortfall Label =
VAR v = SELECTEDVALUE ( stat_breakeven[shortfall] )
RETURN IF ( ISBLANK ( v ), "", FORMAT ( v, "0.0" ) & "x short" )
```

### 2.4 Unit economics

```
Cost Per Incremental Unit = SUM ( dim_mechanic[cost_per_incremental_unit] )
```
Format: Currency, 2 decimals.

```
Avg Selling Price = AVERAGE ( dim_mechanic[avg_price] )
```
Format: Currency, 2 decimals.

```
Value Verdict =
IF ( [Cost Per Incremental Unit] > [Avg Selling Price], "Destroys value", "Viable" )
```

```
Cost vs Price Label =
"$" & FORMAT ( [Cost Per Incremental Unit], "0.00" ) &
" to sell a $" & FORMAT ( [Avg Selling Price], "0.00" ) & " unit"
```

### 2.5 Scenario, driven by what-if parameters

Create two what-if parameters. **Modeling → New parameter → Numeric range.**

**Parameter 1**
- Name: `Gross Margin`
- Minimum 0.20, Maximum 0.50, Increment 0.01, Default 0.35
- Tick "Add slicer to this page"

**Parameter 2**
- Name: `Display Fee`
- Minimum 0, Maximum 25, Increment 0.25, Default 0
- Tick "Add slicer to this page"

Each creates a table with a `Value` measure. Then:

```
Scenario Value =
VAR m = SELECTEDVALUE ( stat_scenario[metric] )
RETURN SUM ( stat_scenario[value] )
```

Helper measures reading the constants. Each uses CALCULATE with an
explicit filter so it ignores whatever else is on the page:

```
TPR Events =
CALCULATE ( SUM ( stat_scenario[value] ),
    stat_scenario[metric] = "TPR events per year", REMOVEFILTERS () )
```

```
TPR Units =
CALCULATE ( SUM ( stat_scenario[value] ),
    stat_scenario[metric] = "TPR units per year", REMOVEFILTERS () )
```

```
TPR Discount =
CALCULATE ( SUM ( stat_scenario[value] ),
    stat_scenario[metric] = "TPR discount per year", REMOVEFILTERS () )
```

```
TPR Base Price =
CALCULATE ( SUM ( stat_scenario[value] ),
    stat_scenario[metric] = "TPR avg base price", REMOVEFILTERS () )
```

```
TPR Lift =
CALCULATE ( SUM ( stat_scenario[value] ),
    stat_scenario[metric] = "TPR lift", REMOVEFILTERS () )
```

```
Display Lift No Cut =
CALCULATE ( SUM ( stat_scenario[value] ),
    stat_scenario[metric] = "Display lift no price cut", REMOVEFILTERS () )
```

Now the scenario itself:

```
Baseline Units = DIVIDE ( [TPR Units], 1 + [TPR Lift] )
```
Format: Whole number.

```
Units If Converted = [Baseline Units] * ( 1 + [Display Lift No Cut] )
```
Format: Whole number.

```
Extra Units = [Units If Converted] - [TPR Units]
```
Format: Whole number.

```
Margin On Extra Units = [Extra Units] * [TPR Base Price] * 'Gross Margin'[Gross Margin Value]
```
Format: Currency, 0 decimals.

```
Discount Released = [TPR Discount]
```
Format: Currency, 0 decimals.

```
Total Benefit = [Margin On Extra Units] + [Discount Released]
```
Format: Currency, 0 decimals.

```
Break Even Fee = DIVIDE ( [Total Benefit], [TPR Events] )
```
Format: Currency, 2 decimals.

```
Programme Cost = 'Display Fee'[Display Fee Value] * [TPR Events]
```
Format: Currency, 0 decimals.

```
Net Benefit = [Total Benefit] - [Programme Cost]
```
Format: Currency, 0 decimals.

```
Pays Verdict =
IF ( [Net Benefit] > 0, "Pays at this fee", "Does not pay at this fee" )
```

```
Break Even Fee Label = "$" & FORMAT ( [Break Even Fee], "0.00" ) & " per store-product-week"
```

---

## Part 3. The five pages

Placement is given as X, Y, Width, Height in pixels. Set them in
**Format visual → General → Properties → Size and style**, not by
dragging. Dragging is how pages end up two pixels out of alignment.

The page furniture is identical on all five pages. Build it once on page
1, select all four items, copy, and paste onto each other page, then edit
the text.

### Page furniture (all pages)

| Element | Visual | X | Y | W | H |
|---|---|---|---|---|---|
| Page title | Text box | 45 | 30 | 1500 | 46 |
| Page subtitle | Text box | 45 | 76 | 1500 | 26 |
| Section tag | Text box | 1560 | 32 | 315 | 24 |
| Rule under header | Line (Shapes → Line) | 45 | 112 | 1830 | 1 |

Title: Segoe UI Semibold 24, colour `#15242E`.
Subtitle: Segoe UI 13, colour `#15242E` at 60% transparency.
Section tag: Segoe UI Semibold 10, colour `#1E6F68`, right-aligned, text
`TRADE SPEND REVIEW`.

**Page titles state the finding, not the contents.** Use these exactly:

| Page | Title | Subtitle |
|---|---|---|
| 1 | The trade budget is $1.19m a year, and nearly all of it is price | Page 1 of 5 · Where the money goes · Built for the Head of Trade Marketing |
| 2 | Two thirds of the apparent effect of promotion is selection | Page 2 of 5 · What each mechanic actually does |
| 3 | A price cut costs $8.65 to sell one more unit that retails for $2.66 | Page 3 of 5 · The cost of an incremental unit |
| 4 | Convert price cuts into displays: $355,000 a year | Page 4 of 5 · The recommendation, with the assumptions you can move |
| 5 | What this analysis can and cannot tell you | Page 5 of 5 · Method and limitations |

### Page 1: Where the money goes

**Five KPI cards.** Y 135, H 126, W 352, and X at 45, 413, 781, 1149, 1517.

| # | Card field | Card title text box below it |
|---|---|---|
| 1 | Revenue Label M | CATEGORY REVENUE / per year |
| 2 | Discount Label M | DISCOUNT GIVEN / per year |
| 3 | Discount Share of Gross | SHARE OF GROSS / given away |
| 4 | Events Per Year | PROMOTION EVENTS / per year |
| 5 | Promoted Week Share | SHARE OF WEEKS PROMOTED / of store-product-weeks |

**Cards have only two text slots and both render above the number.** So
build each card as two objects: the card itself with its own title turned
off, and a text box underneath carrying the label and the note.

- Card: X as above, Y 135, W 352, H 90. Format visual → Callout value →
  font 30, Segoe UI Semibold. Colour `#C0442B` for cards 2 and 3,
  `#15242E` for the rest. Turn **Title off**.
- Label text box: same X, Y 143, W 352, H 22. Text in caps, Segoe UI
  Semibold 9, colour `#15242E` at 60%.
- Note text box: same X, Y 232, W 352, H 20. Segoe UI 9, same muted colour.

**Visual 1: Discount by mechanic.** Clustered bar chart.
X 205, Y 290, W 560, H 250.
- Y axis: `dim_mechanic[mechanic]`
- X axis: `Discount Per Year`
- Format → Data labels **On**, position Outside end
- Format → Columns → Colour → **fx → Format by: Field value** is not
  needed; the theme's ordered ramp applies automatically because the
  mechanic column is sorted.
- Title: `Discount given per year, by mechanic`

**Visual 2: Promotion intensity over time.** Line chart.
X 800, Y 290, W 1075, H 250.
- X axis: `fct_weekly[week_end_date]`, set to **Continuous** not
  Categorical, otherwise 156 week labels will crush the axis
- Y axis: `Promoted Week Share`
- Format → Lines → Stroke width 2, colour `#C0442B`
- Format → Y axis → set Start 0.08 and End 0.58
- Title: `Promotion intensity fell by a third over the window`

**Visual 3: Discount by category.** Clustered bar chart.
X 205, Y 570, W 560, H 250.
- Y axis: `dim_category[category]`
- X axis: `Discount Per Year`
- Format → Columns → default colour `#15242E` at 18% transparency
- Data labels On, Outside end
- Title: `Discount by category, per year`

**Visual 4: What this page says.** Text box.
X 800, Y 570, W 1075, H 250. Give it a white fill and a `#15242E` border
at 12% transparency to match the visual frames. Three short paragraphs,
copy from the mockup.

### Page 2: What each mechanic does

**Visual 1: Naive against like-for-like.** Clustered column chart.
X 45, Y 135, W 1150, H 450.
- X axis: `dim_mechanic[mechanic]`
- Y axis, two fields in this order: `Lift Naive Pct`, then `Lift Pct`

You need these two:

```
Lift Pct = SUM ( dim_mechanic[lift] ) * 100
```
```
Lift Naive Pct = SUM ( dim_mechanic[lift_naive] ) * 100
```
Both format: Whole number.

- Format → Columns → Colour: series 1 `#15242E` at 72% transparency,
  series 2 `#C0442B`
- Data labels On
- Legend On, top left. Rename the series by renaming the measures in the
  Fields well: click the measure in the well → rename to
  `Raw comparison` and `Like-for-like`
- Title: `Lift per promotion: raw comparison against like-for-like`

**Visual 2: The placebo callout.** Text box.
X 1215, Y 135, W 660, H 450. White fill, bordered. Copy the text from the
mockup. Put the two numbers, +12.6% and +6.6%, in `#C0442B` bold.

**Visual 3: Lift with confidence intervals.** Clustered bar chart.
X 215, Y 615, W 1660, H 290.
- Y axis: `dim_mechanic[mechanic]`
- X axis: `Lift Pct`
- Format → Error bars → **On**, Type: By field, Lower `lift_lo`, Upper
  `lift_hi`. If your version has no error bars option for bar charts, add
  `Lift CI Label` as a second data label instead by putting it in Tooltips
  and turning on **Detail labels**.
- Data labels On, and set the label to the measure `Lift Label`
- Title: `Like-for-like lift with 95% confidence intervals`

### Page 3: Cost of a unit

**Visual 1: Cost per incremental unit against selling price.** Clustered
bar chart. X 215, Y 135, W 830, H 330.
- Y axis: `dim_mechanic[mechanic]`
- X axis: `Cost Per Incremental Unit`, then `Avg Selling Price`
- Colours: `#C0442B` and `#15242E` at 70% transparency
- Data labels On
- Title: `Cost per incremental unit against what the unit sells for`

**Visual 2: Read these two bars together.** Text box.
X 1065, Y 135, W 810, H 330. White fill, bordered.

**Visual 3: Break-even lift.** Clustered column chart.
X 215, Y 500, W 1660, H 330.
- X axis: `stat_breakeven[mechanic]`
- Y axis: `Lift Needed Pct`, then `Lift Delivered Pct`

```
Lift Needed Pct = SUM ( stat_breakeven[lift_needed] ) * 100
Lift Delivered Pct = SUM ( stat_breakeven[lift_delivered] ) * 100
```

- **Add a page filter**: drag `stat_breakeven[gross_margin]` to Filters on
  this page, set to 0.35. Without it the chart sums all seven margin rows
  and the numbers will be seven times too big. This is the single easiest
  mistake to make on this page.
- Data labels On
- Title: `Lift each mechanic would need just to recover its own discount, at 35% gross margin`

**Visual 4:** Text box at X 215, Y 850, W 1660, H 40, italic, carrying the
one-line conclusion from the mockup.

### Page 4: The recommendation

**Five KPI cards**, same two-object pattern as page 1. Y 135, H 126,
W 352, X at 45, 413, 781, 1149, 1517.

| # | Field | Label / note |
|---|---|---|
| 1 | Extra Units | EXTRA UNITS / per year |
| 2 | Discount Released | DISCOUNT RELEASED / per year |
| 3 | Margin On Extra Units | MARGIN ON EXTRA UNITS / at the margin you set |
| 4 | Total Benefit | TOTAL ANNUAL BENEFIT / 74% of it is discount released |
| 5 | Break Even Fee | BREAK-EVEN DISPLAY FEE / per store-product-week |

Card 5 in `#B8860B`, cards 2 and 4 in `#C0442B`, the rest `#15242E`.

**The two slicers.** Both what-if parameters created in 2.5 drop a slicer
onto the page. Place them:
- Gross Margin slicer: X 45, Y 290, W 352, H 70
- Display Fee slicer: X 45, Y 375, W 352, H 70
- Format each → Slicer settings → Style → **Single value**, which gives
  the draggable handle rather than a list.

**Visual: Where the volume goes.** Clustered column chart.
X 420, Y 290, W 620, H 390.
Power BI cannot plot three measures as three bars on one category axis
directly. Build the category with a small DAX table:

```
Volume Steps =
DATATABLE ( "step", STRING, "sort", INTEGER,
  { { "Baseline, no promotion", 1 },
    { "Today, price cut", 2 },
    { "If converted, display with no cut", 3 } } )
```

Sort `step` by `sort`, then:

```
Volume Step Value =
SWITCH ( SELECTEDVALUE ( 'Volume Steps'[sort] ),
    1, [Baseline Units],
    2, [TPR Units],
    3, [Units If Converted] )
```
Format: Whole number.

- X axis `Volume Steps[step]`, Y axis `Volume Step Value`, data labels On
- Title: `Where the volume goes`

**Visual: Sensitivity matrix.** Matrix.
X 1060, Y 290, W 815, H 390.
- Rows: `stat_breakeven[gross_margin]`
- Columns: you need a fee axis. Add:

```
Fee Steps = GENERATESERIES ( 0, 25, 2.5 )
```
Rename the column to `fee`. Columns: `Fee Steps[fee]`.
- Values:

```
Net Benefit Grid =
VAR g = SELECTEDVALUE ( stat_breakeven[gross_margin] )
VAR f = SELECTEDVALUE ( 'Fee Steps'[fee] )
RETURN [Extra Units] * [TPR Base Price] * g + [Discount Released] - f * [TPR Events]
```
Format: Currency, 0 decimals.

- Format → Cell elements → **Background colour → On → fx**. Set Format
  style to **Gradient**, Minimum `#C0442B`, Centre `#F6F7F4`, Maximum
  `#1E6F68`, and tick **Add a middle colour** with Centre set to **Number
  0**. Pinning the midpoint to zero is what makes the sign readable at a
  glance. A gradient with the midpoint at zero shows the crossing
  correctly; Rules are not needed here.
- Title: `Net annual benefit by gross margin and display fee`

**Visual: The one thing to check.** Text box.
X 45, Y 700, W 1830, H 290. White fill, bordered. Put
`Break Even Fee Label` nearby as a card if you want it live, or type the
text and let the card above carry the number.

### Page 5: Method and limits

All four elements are text boxes with a white fill and a bordered frame.

| Element | X | Y | W | H |
|---|---|---|---|---|
| How the estimates were identified | 45 | 135 | 900 | 420 |
| Limitations | 975 | 135 | 900 | 420 |
| What would change the answer | 45 | 585 | 1830 | 330 |
| Source line | 45 | 930 | 1830 | 40 |

Copy the content from `design/page-5-method-and-limitations.png`. Put the
two placebo numbers in `#C0442B` bold.

---

## Part 4. Before you export

Work through this list. It is the one that would have saved the last
export.

1. **Set both sliders on page 4 to their base values**: Gross Margin
   0.35, Display Fee 0. An exported PDF freezes whatever the sliders were
   last dragged to, and a figure on the page that disagrees with the memo
   costs more credibility than any other single thing in the file.
2. Check the page 3 gross margin page filter is set to 0.35.
3. On every page, **View → Page view → Actual size**, and confirm nothing
   overflows the canvas.
4. Check each page's canvas is 1920 x 1080. It does not inherit.
5. Click each visual and confirm **Title** is on and reads as a finding,
   not a field name.
6. **Edit interactions**: on page 1, select the mechanic bar chart and set
   it to not filter the time series. Home → Edit interactions → click the
   None icon on the line chart. Cross-filtering a time series by a single
   mechanic is almost never what a reader wants.
7. Check the matrix on page 4 has no horizontal scrollbar. If it does,
   widen it or reduce the fee steps from 2.5 to 5.
8. **File → Export → Export to PDF.**
9. Convert to PNGs for the README:
   `pdftoppm -png -r 150 dashboard.pdf dashboard-page`

---

## Appendix: quirks worth knowing

- **A card shows `--`** when its measure returns BLANK. Wrap the inner
  expression in `COALESCE ( ..., 0 )`.
- **A clustered column chart is the 4th icon in the gallery.** The 6th is
  100% stacked, which will silently render every bar at 100% and look
  like a filter bug. Hover to check the tooltip before clicking.
- **Sort-by columns must come from the data**, never from a DAX calculated
  column derived from the column being sorted. That is a circular
  dependency and Power BI refuses it.
- **A date axis defaults to a hierarchy.** For the time series on page 1,
  click the field in the well and choose the plain date, not Date
  Hierarchy, then set the axis to Continuous.
- **Currency symbols**: if the Format dropdown refuses a symbol, build the
  string with a FORMAT() measure as in Part 2.3 and use that as the card
  field instead.
