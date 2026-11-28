import duckdb, pandas as pd, numpy as np, pyfixest as pf
pd.set_option('display.width', 240)
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week'] = pd.to_datetime(d.week_end_date)
d['log_units'] = np.log(d.units)
d['log_price'] = np.log(d.price)
d['upc_week']  = d.upc.astype(str) + "_" + d.week_end_date.astype(str)
d['series']    = d.store_id.astype(str) + "_" + d.upc.astype(str)
d['disc'] = d.discount_depth.fillna(0)
for s in ['TPR only','display only','feature only','feature+display']:
    d['m_' + s.replace(' ','_').replace('+','_')] = (d.promo_state == s).astype(int)
print(f"rows={len(d):,}  min units={d.units.min()}  upc-week cells={d.upc_week.nunique():,}  series={d.series.nunique():,}")

def show(m, title, keep=None):
    t = m.tidy()
    if keep: t = t[t.index.str.contains(keep)]
    out = t[['Estimate','Std. Error','Pr(>|t|)']].copy()
    out['lift_%'] = (np.exp(out['Estimate'])-1)*100
    out['ci_lo_%'] = (np.exp(out['Estimate']-1.96*out['Std. Error'])-1)*100
    out['ci_hi_%'] = (np.exp(out['Estimate']+1.96*out['Std. Error'])-1)*100
    print(f"\n--- {title} ---")
    print(out.round(4).to_string())

M = "m_TPR_only + m_display_only + m_feature_only + m_feature_display"

print("\n" + "="*78)
print("SPEC 1. Naive: no controls at all (the Stage 4 picture, for contrast)")
print("="*78)
show(pf.feols(f"log_units ~ {M}", data=d, vcov={'CRV1':'series'}), "naive", "^m_")

print("\n" + "="*78)
print("SPEC 2. MAIN: UPC x week fixed effects + store fixed effects")
print("  compares stores against each other inside the same product-week")
print("="*78)
m2 = pf.feols(f"log_units ~ {M} | upc_week + store_id", data=d, vcov={'CRV1':'series'})
show(m2, "within product-week, across stores", "^m_")

print("\n" + "="*78)
print("SPEC 3. MAIN + discount depth held constant")
print("  mechanic coefficients now mean: effect of the mechanic at equal discount")
print("="*78)
m3 = pf.feols(f"log_units ~ {M} + disc | upc_week + store_id", data=d, vcov={'CRV1':'series'})
show(m3, "mechanic at equal discount", "^(m_|disc)")

print("\n" + "="*78)
print("SPEC 4. Price elasticity by category (log-log, within product-week)")
print("="*78)
for c in sorted(d.category.unique()):
    sub = d[d.category==c]
    mm = pf.feols("log_units ~ log_price | upc_week + store_id", data=sub, vcov={'CRV1':'series'})
    t = mm.tidy().loc['log_price']
    print(f"  {c:24} elasticity={t['Estimate']:+.3f}  se={t['Std. Error']:.3f}  p={t['Pr(>|t|)']:.2e}  n={len(sub):,}")
mm = pf.feols("log_units ~ log_price | upc_week + store_id", data=d, vcov={'CRV1':'series'})
t = mm.tidy().loc['log_price']
print(f"  {'ALL':24} elasticity={t['Estimate']:+.3f}  se={t['Std. Error']:.3f}  p={t['Pr(>|t|)']:.2e}")
