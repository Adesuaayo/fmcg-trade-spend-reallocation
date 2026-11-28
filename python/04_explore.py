import duckdb, pandas as pd, numpy as np
pd.set_option('display.width', 220)
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week'] = pd.to_datetime(d.week_end_date)

print("=== A. VOLUME DISTRIBUTION ===")
print(f"  units: mean={d.units.mean():.1f} median={d.units.median():.0f} p90={d.units.quantile(.9):.0f} max={d.units.max():,}")
print(f"  skew={d.units.skew():.1f}; share of total units from the top 10% of rows: {d.units.nlargest(int(len(d)*.1)).sum()/d.units.sum():.0%}")
print("  by category (median units/week/store):")
print(d.groupby('category').units.agg(['median','mean','sum']).round(1).to_string())

print("\n=== B. TIME BEHAVIOUR ===")
wk = d.groupby('week').agg(units=('units','sum'), promo=('promoted','mean'), disc=('discount_depth','mean'))
print(f"  weekly total units: first 13wk mean={wk.units.head(13).mean():,.0f}  last 13wk mean={wk.units.tail(13).mean():,.0f}  change={wk.units.tail(13).mean()/wk.units.head(13).mean()-1:+.1%}")
yr = d.assign(y=d.week.dt.year).groupby('y').units.sum()
print(f"  units by year: {yr.to_dict()}")
mo = d.assign(m=d.week.dt.month).groupby('m').units.mean()
print(f"  strongest month (mean units/row): {mo.idxmax()} at {mo.max():.1f}; weakest: {mo.idxmin()} at {mo.min():.1f}; ratio={mo.max()/mo.min():.2f}x")
print(f"  promotion intensity: first 13wk={wk.promo.head(13).mean():.1%}  last 13wk={wk.promo.tail(13).mean():.1%}")

print("\n=== C. WITHIN-SERIES LIFT (descriptive, not causal) ===")
base = d[~d.promoted].groupby(['store_id','upc']).units.mean().rename('base_units')
d2 = d.join(base, on=['store_id','upc'])
d2 = d2[d2.base_units.notna() & (d2.base_units > 0)]
d2['rel'] = d2.units / d2.base_units
g = d2.groupby('promo_state').agg(rows=('rel','size'), lift=('rel','median'),
                                  mean_lift=('rel','mean'), disc=('discount_depth','mean'))
g['lift_per_10pp_disc'] = (g.lift - 1) / (g.disc*100/10)
print(g.round(3).to_string())

print("\n=== D. DOES VISIBILITY ALONE WORK? (promoted rows with no price cut) ===")
nz = d2[(d2.promo_state!='none')]
zero = nz[nz.discount_depth <= 0.001]
print(f"  promoted rows with no discount: {len(zero):,} ({len(zero)/len(nz):.1%} of promoted)")
print(zero.groupby('promo_state').agg(rows=('rel','size'), median_lift=('rel','median')).round(3).to_string())

print("\n=== E. SEGMENTS ===")
print("  median lift by category x state:")
print(d2.pivot_table(index='category', columns='promo_state', values='rel', aggfunc='median').round(2).to_string())
print("\n  median lift by tier x state (tier-undetermined stores excluded):")
print(d2[~d2.tier_undetermined].pivot_table(index='tier', columns='promo_state', values='rel', aggfunc='median').round(2).to_string())

print("\n=== F. POST-PROMOTION DIP (descriptive event study) ===")
s = d2.sort_values(['store_id','upc','week']).copy()
s['prev_promo'] = s.groupby(['store_id','upc']).promoted.shift(1)
s['prev2'] = s.groupby(['store_id','upc']).promoted.shift(2)
q = s[(~s.promoted)]
print(f"  un-promoted week, median rel-to-baseline:")
print(f"    after a promoted week      : {q[q.prev_promo==True].rel.median():.3f}  (n={ (q.prev_promo==True).sum():,})")
print(f"    after an un-promoted week  : {q[q.prev_promo==False].rel.median():.3f}  (n={ (q.prev_promo==False).sum():,})")
print(f"    two weeks after a promotion: {q[(q.prev_promo==False)&(q.prev2==True)].rel.median():.3f}")
