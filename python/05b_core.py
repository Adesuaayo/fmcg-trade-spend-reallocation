import duckdb, pandas as pd, numpy as np, pyfixest as pf, warnings
warnings.filterwarnings('ignore')
pd.set_option('display.width', 240)
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['log_units']=np.log(d.units); d['log_price']=np.log(d.price)
d['upc_week']=d.upc.astype(str)+"_"+d.week_end_date.astype(str)
d['series']=d.store_id.astype(str)+"_"+d.upc.astype(str)
d['disc']=d.discount_depth.fillna(0)
for s in ['TPR only','display only','feature only','feature+display']:
    d['m_'+s.replace(' ','_').replace('+','_')]=(d.promo_state==s).astype(int)
M="m_TPR_only + m_display_only + m_feature_only + m_feature_display"
def lift(m,k):
    t=m.tidy()
    r=t.loc[k]; e,se=r['Estimate'],r['Std. Error']
    return f"{(np.exp(e)-1)*100:+6.1f}%  [{(np.exp(e-1.96*se)-1)*100:+6.1f}, {(np.exp(e+1.96*se)-1)*100:+6.1f}]  p={r['Pr(>|t|)']:.2e}"

print("=== S5. Zero-discount promotions only, under the same design ===")
z = d[(d.disc<=0.001)]
print(f"  rows: {len(z):,} (all un-promoted rows plus promoted rows with no price cut)")
m = pf.feols(f"log_units ~ {M} | upc_week + store_id", data=z, vcov={'CRV1':'series'})
for k in ['m_display_only','m_feature_only','m_feature_display']:
    print(f"  {k:20} {lift(m,k)}")
print("  (TPR only is absent by construction: a TPR is a price cut)")

print("\n=== S6. Elasticity, fixing the specification ===")
print("  a) all rows, controlling for promotion mechanic:")
for c in sorted(d.category.unique())+['ALL']:
    sub = d if c=='ALL' else d[d.category==c]
    mm=pf.feols(f"log_units ~ log_price + {M} | upc_week + store_id", data=sub, vcov={'CRV1':'series'})
    t=mm.tidy().loc['log_price']
    print(f"    {c:24} {t['Estimate']:+.3f}  se={t['Std. Error']:.3f}  p={t['Pr(>|t|)']:.1e}")
print("  b) un-promoted rows only (price variation is everyday pricing):")
up = d[~d.promoted]
for c in sorted(d.category.unique())+['ALL']:
    sub = up if c=='ALL' else up[up.category==c]
    mm=pf.feols("log_units ~ log_price | upc_week + store_id", data=sub, vcov={'CRV1':'series'})
    t=mm.tidy().loc['log_price']
    print(f"    {c:24} {t['Estimate']:+.3f}  se={t['Std. Error']:.3f}  p={t['Pr(>|t|)']:.1e}  n={len(sub):,}")

print("\n=== S7. Restricted to product-weeks that contain both arms (the clean design) ===")
g = d.groupby('upc_week').promoted.agg(['sum','count'])
mixed = g[(g['sum']>0)&(g['sum']<g['count'])].index
dm = d[d.upc_week.isin(mixed)]
print(f"  rows: {len(dm):,} ({len(dm)/len(d):.1%})")
m=pf.feols(f"log_units ~ {M} | upc_week + store_id", data=dm, vcov={'CRV1':'series'})
for k in ['m_TPR_only','m_display_only','m_feature_only','m_feature_display']:
    print(f"  {k:20} {lift(m,k)}")

print("\n=== S8. Robustness: derived reference price instead of BASE_PRICE ===")
d['disc_d']=d.discount_depth_derived.fillna(0)
m=pf.feols(f"log_units ~ {M} + disc_d | upc_week + store_id", data=d, vcov={'CRV1':'series'})
for k in ['m_TPR_only','m_display_only','m_feature_only','m_feature_display','disc_d']:
    print(f"  {k:20} {lift(m,k)}")

print("\n=== S9. Why bag snacks looked positive: price variation available ===")
for c in sorted(d.category.unique()):
    s=d[d.category==c]
    w = s.groupby('upc_week').log_price.std().median()
    sp = s.groupby('upc_week').price.nunique().median()
    print(f"  {c:24} median within-cell sd(log price)={w:.4f}  median distinct prices per cell={sp:.0f}  promoted share={s.promoted.mean():.1%}")
