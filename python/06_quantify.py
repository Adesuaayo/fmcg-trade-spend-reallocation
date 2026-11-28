import duckdb, pandas as pd, numpy as np
pd.set_option('display.width',200)
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date)
# discount dollars actually given away at shelf
d['disc_usd'] = ((d.base_price_filled - d.price).clip(lower=0) * d.units)
WEEKS = d.week.nunique(); YEARS = WEEKS/52
print(f"window: {WEEKS} weeks = {YEARS:.2f} years; stores={d.store_id.nunique()}; products={d.upc.nunique()}\n")

print("=== ACTUALS, directly from the data, annualised ===")
g = d.groupby('promo_state').agg(rows=('units','size'), units=('units','sum'),
                                 revenue=('spend','sum'), discount=('disc_usd','sum'))
g['disc_pct_of_rev'] = g.discount/(g.revenue+g.discount)
ann = g[['units','revenue','discount']]/YEARS
ann.columns=['units_yr','revenue_yr','discount_yr']
out = g[['rows']].join(ann).join(g[['disc_pct_of_rev']])
print(out.round(0).to_string())
print(f"\n  TOTAL annual revenue  : ${g.revenue.sum()/YEARS:,.0f}")
print(f"  TOTAL annual discount : ${g.discount.sum()/YEARS:,.0f}  ({g.discount.sum()/(g.revenue.sum()+g.discount.sum()):.1%} of gross)")

print("\n=== THE TPR BLOCK, which is the reallocation candidate ===")
t = d[d.promo_state=='TPR only']
tpr_events = len(t)
print(f"  store-product-weeks on TPR only : {tpr_events:,}  ({tpr_events/YEARS:,.0f} per year)")
print(f"  units sold under TPR            : {t.units.sum():,}  ({t.units.sum()/YEARS:,.0f} per year)")
print(f"  revenue under TPR               : ${t.spend.sum()/YEARS:,.0f} per year")
print(f"  discount given under TPR        : ${t.disc_usd.sum()/YEARS:,.0f} per year")
print(f"  average discount per event      : ${t.disc_usd.mean():.2f}")
print(f"  average units per event         : {t.units.mean():.1f}")
print(f"  mean realised price             : ${t.price.mean():.2f}  (base ${t.base_price_filled.mean():.2f})")

print("\n=== DISPLAY, for comparison ===")
dz = d[(d.promo_state=='display only')]
dz0 = dz[dz.discount_depth.fillna(0)<=0.001]
print(f"  display-only events             : {len(dz):,}  of which zero-discount: {len(dz0):,}")
print(f"  discount given under display    : ${dz.disc_usd.sum()/YEARS:,.0f} per year")
print(f"  average discount per event      : ${dz.disc_usd.mean():.2f}")

print("\n=== BASELINE: what would TPR volume have been with no promotion? ===")
LIFT_TPR, LIFT_DISP0 = 0.0785, 0.2755   # Stage 5 corrected design
base_units = t.units.sum()/ (1+LIFT_TPR)
print(f"  units under TPR                 : {t.units.sum():,.0f}")
print(f"  implied baseline (no promo)     : {base_units:,.0f}")
print(f"  incremental units from TPR      : {t.units.sum()-base_units:,.0f}  ({(t.units.sum()-base_units)/YEARS:,.0f}/yr)")
print(f"  cost per incremental unit       : ${t.disc_usd.sum()/(t.units.sum()-base_units):,.2f}")
print(f"  ... against a mean selling price of ${t.price.mean():.2f}")
