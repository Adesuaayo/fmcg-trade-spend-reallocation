# Corrections to the exported dashboard

Reviewed against the five mockups, page by page. 27 items. Work top to
bottom; the global fixes in Part 0 clear several page-level items at once.

**Two things first, because they are about the numbers, not the layout.**

1. **Your `49,791` on page 1 is correct and my mockup's `49,788` was
   wrong.** I annualised before excluding the 37 ineligible rows. Do not
   change your card. I have corrected my own figure.
2. **Page 3 caption says display "reaches 42% against the 21% it needs".
   The figure is 61 percent**, not 21. Corrected text is in item 3.7.

---

## Part 0. Global fixes, do these once

### 0.1 Re-import `dim_mechanic.csv`

I have added a `color_hex` column so bars can be coloured from the data
instead of by hand. **Home → Refresh**. If the column does not appear,
Transform data → select the query → Refresh Preview → Close & Apply.

| Mechanic | Hex |
|---|---|
| TPR only | `#F0C9BE` |
| Display only | `#DD8A74` |
| Feature only | `#C0442B` |
| Feature + display | `#7E2A1B` |

The ramp runs light to dark in order of how much the mechanic does. The
point is that a mechanic keeps the same colour on every page, so a reader
learns it once.

### 0.2 Fix the percentage measures

Your lift labels read `14` and `8` because the measures multiply by 100
and carry no format. Change both to return the raw proportion and let the
format add the percent sign.

Edit `Lift Pct`:
```
Lift Pct = SUM ( dim_mechanic[lift] )
```
Edit `Lift Naive Pct`:
```
Lift Naive Pct = SUM ( dim_mechanic[lift_naive] )
```
Edit `Lift Needed Pct`:
```
Lift Needed Pct = SUM ( stat_breakeven[lift_needed] )
```
Edit `Lift Delivered Pct`:
```
Lift Delivered Pct = SUM ( stat_breakeven[lift_delivered] )
```

For each: **Measure tools → Format → Percentage**, decimals **0**.

Labels then read `8%`, `42%`, `102%` and the axes read `0%, 100%, 200%`.
There is no plus sign and that is fine, because every value is positive.
A plus would need a custom format string, which your build does not offer.

### 0.3 Set the remaining sort column

You set this for `dim_mechanic` and `fct_weekly`. `stat_breakeven` was
missing from my guide, which is why page 3's bottom chart is in the wrong
order.

Data pane → `stat_breakeven[mechanic]` → **Column tools → Sort by column
→ mechanic_sort**.

### 0.4 Turn off visual headers

The matrix on page 4 shows a `Filter (0)` button in the corner. That is
the visual header, and it prints.

Select each visual → Format visual → **General → Header icons → Off**.
Faster: File → Options and settings → Options → **Current file → Report
settings** and look for the visual header option, then re-export.

---

## Page 1

### 1.1 Remove the `(Blank)` row

`fct_weekly` contains `No promotion` rows, and that value does not exist
in `dim_mechanic`, so Power BI invents a blank member to hold them.

Select the bar chart. In the **Filters** pane, under *Filters on this
visual*, click `mechanic` → Filter type **Advanced filtering** → **is not
blank** → Apply filter.

Do not fix this by hiding the axis label. The blank row would still be in
the totals.

### 1.2 Colour the bars individually

Select the chart → Format visual → **Bars → Colors** → click the **fx**
button.

In the dialog: Format style **Field value**, and "What field should we
base this on?" → `dim_mechanic[color_hex]`. OK.

All four bars take their own colour and keep it on every page where you
repeat this.

### 1.3 Build the two line labels

These are **constant lines**, not text boxes, so they move with the axis.

Select the line chart → **Analytics** pane (the magnifying glass next to
the paint roller) → **Constant line → Add**.

Line 1:
- Value `0.325`
- Name it `First 13 weeks` (click the line's name at the top of the card)
- Colour `#15242E`, Transparency 40, Line style **Dashed**
- **Data label → On**
- Horizontal position **Left**, Vertical position **Above**
- Style **Name and value**, Colour `#15242E`

Then **Add** a second line:
- Value `0.226`
- Name it `Last 13 weeks`
- Colour `#C0442B`, Transparency 0, Line style **Dashed**
- Data label **On**, Horizontal position **Right**, Vertical **Below**
- Style **Name and value**, Colour `#C0442B`

They will read `First 13 weeks 32.5%` and `Last 13 weeks 22.6%`, which is
what the mockup annotations said.

### 1.4 The x axis is not wrong

Yours reads Jul 2009 to Jan 2012; mine read Jan 2009 to Jan 2012. Both
plot the same 156 weeks. Power BI chooses its own tick spacing on a
continuous date axis and started yours at the first July. The data is
right and the line starts in the correct place.

If you want to force it: X axis → **Type: Categorical** gives you every
week, which is unreadable at 156 points. Leave it as it is.

### 1.5 Category labels in caps

`COLD CEREAL` is how the source file stores it. To title-case it: Transform
data → select `dim_category` → click the `category` column → **Transform →
Format → Capitalize Each Word** → Close & Apply. Cosmetic, your call.

---

## Page 2

### 2.1 Labels with no percent sign

Fixed by 0.2.

### 2.2 Replace the error bars with a table

Your error bars render as a few pixels with the data label sitting on top,
because the confidence intervals are tight: plus or minus one point on a
42 point effect. At this scale an error bar cannot be read, and the
collision makes `102` look like `l02`.

A bar chart cannot show text data labels, so the honest version is a table
with a data bar. **Delete the bottom bar chart** and build this instead:

1. Insert a **Table** visual. Size and style: X 215, Y 615, W 1660, H 290.
2. Columns, in order: `dim_mechanic[mechanic]`, `Lift Pct`, `Lift CI Label`.
3. Rename the headers by double-clicking them: `Mechanic`, `Like-for-like lift`, `95% confidence interval`.
4. Format visual → **Cell elements** → Series `Lift Pct` → **Data bars → On**
   → fx → Positive bar colour `#C0442B`, Show bar only **Off**.
5. Format visual → Values → Font size 12. Column headers → Font size 11,
   background `#15242E`, font colour white.
6. Title: `Like-for-like lift with 95% confidence intervals`

You now get the bar and the interval as readable text, which the chart
could not do.

### 2.3 Colour the like-for-like bars

Top chart: leave it. Two measures means two series, and grey against rust
is the right encoding for "before and after adjustment". Set them
explicitly: Format visual → Bars → Colors → `Lift Naive Pct` `#15242E` at
72% transparency, `Lift Pct` `#C0442B`.

### 2.4 Two text errors in the callout

`It did: +12.6% P < 0.007` should be:

```
It did: +12.6%, p < 0.001.
```

And `model is        measuring` has stray spaces. Retype that paragraph:

```
A display next week cannot raise sales this week. So if it predicts them, the model is measuring the retailer putting displays where demand already is.
```

---

## Page 3

### 3.1 Bottom chart is in the wrong order

Fixed by 0.3. If it does not reorder, click the visual's **More options
(...) → Sort axis → mechanic → Sort ascending**.

### 3.2 Top chart title is auto-generated

`Discount cost per extra unit and Unit sells for by mechanic` is Power BI's
default. Format visual → General → Title → Text:

```
Cost per incremental unit against what the unit sells for
```

### 3.3 Move the legend out of the plot area

It is sitting inside the chart, bottom right, over the bars. Format visual
→ **Legend → Position: Top left**.

### 3.4 Set the two series colours

Format visual → Bars → Colors → `Cost Per Incremental Unit` `#C0442B`,
`Avg Selling Price` `#15242E` at 70% transparency.

### 3.5 Percent labels on the bottom chart

Fixed by 0.2.

### 3.6 Missing full stop

`whatever the gross margin turns out to be` needs a full stop.

### 3.7 The caption is wrong

Replace the italic line under the bottom chart with exactly this:

```
Not one mechanic recovers its own discount at a 35% gross margin. Display, the best of the four, reaches 42% against the 61% it needs.
```

Yours says `recover` for `recovers` and `21%` for `61%`.

---

## Page 4

This page is the closest to the mockup. Four small things.

### 4.1 Colour the three volume bars

They are all rust, so the comparison does nothing. This chart is
before-and-after, not the mechanic ramp, so it uses its own three colours.

Format visual → Bars → Colors → **fx** is not needed here; instead add
`Volume Steps[step]` to the **Legend** well as well as the X axis. Each
step becomes its own series and you can colour them:

| Step | Hex |
|---|---|
| Baseline, no promotion | `#15242E` at 70% transparency |
| Today, price cut | `#DD8A74` |
| If converted, display with no cut | `#C0442B` |

Then Format visual → **Legend → Off**, since the axis already names them.

### 4.2 Rename the matrix row header

It reads `margin`. Transform data → `Margin Steps` → rename the column to
`Gross margin` → Close & Apply. Or double-click the header in the visual.

### 4.3 Card 3 note

`at 35% margin you set` reads awkwardly and will be wrong the moment
someone moves the slider. Change to:

```
at the margin you set
```

### 4.4 Missing full stop

`it is one editable cell in the model` needs a full stop.

---

## Page 5

### 5.1 The last line is cut off

`Flat end-cap fees sink i` is truncated. The text box is too short for its
content. Increase its height to **H 360** (from 330), or reduce the font to
11. Then retype the line in full:

```
Per-case allowances make the recommendation pass by more than tenfold. Flat end-cap fees sink it. The data cannot say which applies.
```

### 5.2 The method steps have lost their numbering

They read as eight flat paragraphs. Rebuild the left box as four numbered
pairs, with the step name bold and the description plain:

```
1. No controls
Display looked worth +113%. Confuses the mechanic with which products get promoted.

2. Product-week and store effects
Compares stores inside the same product-week. Display fell to +53%.

3. Placebo test
Next week's display predicted +12.6% this week. It cannot. So step 2 was still biased.

4. Product-week and store-product effects
Absorbs persistently strong store-products. Placebo halved to +6.6%.
```

Bold each numbered line. Leave the closing red paragraph as it is.

### 5.3 Three typos

- `mecha nic` → `mechanic`
- `+12.6% this week It cannot` → `+12.6% this week. It cannot.`
- `break -even` → `break-even`

### 5.4 The boxes have no border

Pages 1 to 4 use white panels with a hairline border. Page 5's text boxes
are borderless, so the page looks unfinished next to the others.

Select each of the four → Format → General → **Effects → Background: On**,
colour white → **Border: On**, colour `#15242E`, transparency 88, rounded
corners 2.

---

## Before you re-export

1. Gross Margin slider **0.35**, Display Fee slider **0.00**.
2. Page 3 gross margin page filter still **0.35**.
3. Page 1 bar chart blank filter still applied.
4. Every page 1920 x 1080.
5. File → Export → Export to PDF.
