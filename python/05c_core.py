import duckdb, pandas as pd, numpy as np, pyfixest as pf, warnings
warnings.filterwarnings('ignore')
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date)
d['log_units']=np.log(d.units)
d['upc_week']=d.upc.astype(str)+"_"+d.week_end_date.astype(str)
d['series']=d.store_id.astype(str)+"_"+d.upc.astype(str)
d['store_week']=d.store_id.astype(str)+"_"+d.week_end_date.astype(str)

print("=== S10. CANNIBALISATION, within product-week across stores ===")
d['n_other'] = d.groupby(['store_id','category','week']).promoted.transform('sum') - d.promoted.astype(int)
un = d[~d.promoted].copy()
m = pf.feols("log_units ~ n_other | upc_week + store_id", data=un, vcov={'CRV1':'series'})
t = m.tidy().loc['n_other']
print(f"  un-promoted rows n={len(un):,}")
print(f"  each additional promoted item in the same category/store/week:")
print(f"    {(np.exp(t['Estimate'])-1)*100:+.2f}%  [{(np.exp(t['Estimate']-1.96*t['Std. Error'])-1)*100:+.2f}, {(np.exp(t['Estimate']+1.96*t['Std. Error'])-1)*100:+.2f}]  p={t['Pr(>|t|)']:.2e}")
print(f"  mean other-promoted items when something else is on promo: {un[un.n_other>0].n_other.mean():.2f}")

print("\n=== S11. Is the TPR null a power problem? ===")
sub=d.copy()
sub['m_TPR']= (sub.promo_state=='TPR only').astype(int)
m=pf.feols("log_units ~ m_TPR + m_disp + m_feat + m_fd | upc_week + store_id",
           data=sub.assign(m_disp=(sub.promo_state=='display only').astype(int),
                           m_feat=(sub.promo_state=='feature only').astype(int),
                           m_fd=(sub.promo_state=='feature+display').astype(int)),
           vcov={'CRV1':'series'})
t=m.tidy().loc['m_TPR']
lo,hi=(np.exp(t['Estimate']-1.96*t['Std. Error'])-1)*100,(np.exp(t['Estimate']+1.96*t['Std. Error'])-1)*100
print(f"  TPR only: n={int(sub.m_TPR.sum()):,} treated rows; 95% CI = [{lo:+.2f}%, {hi:+.2f}%]")
print(f"  -> the interval excludes anything above {hi:.1f}%. This is a precise null, not an underpowered one.")

print("\n=== S12. Does TPR work anywhere? by category and by discount depth ===")
for c in sorted(d.category.unique()):
    s=d[d.category==c].copy()
    s['m_TPR']=(s.promo_state=='TPR only').astype(int)
    s['m_disp']=(s.promo_state=='display only').astype(int)
    s['m_feat']=(s.promo_state=='feature only').astype(int); s['m_fd']=(s.promo_state=='feature+display').astype(int)
    mm=pf.feols("log_units ~ m_TPR + m_disp + m_feat + m_fd | upc_week + store_id", data=s, vcov={'CRV1':'series'})
    t=mm.tidy().loc['m_TPR']
    print(f"  {c:24} TPR {(np.exp(t['Estimate'])-1)*100:+6.1f}%  p={t['Pr(>|t|)']:.2e}")
dd=d[d.promo_state.isin(['TPR only','none'])].copy()
dd['q']=pd.cut(dd.discount_depth.fillna(0), [-.01,.001,.10,.20,.30,1], labels=['0','0-10%','10-20%','20-30%','30%+'])
print("\n  TPR by discount depth band (reference: un-promoted):")
for b in ['0-10%','10-20%','20-30%','30%+']:
    s=dd[(dd.q==b)|(dd.promo_state=='none')].copy()
    s['m_TPR']=(s.promo_state=='TPR only').astype(int)
    mm=pf.feols("log_units ~ m_TPR | upc_week + store_id", data=s, vcov={'CRV1':'series'})
    t=mm.tidy().loc['m_TPR']
    print(f"    {b:8} n={int(s.m_TPR.sum()):>6,}  {(np.exp(t['Estimate'])-1)*100:+6.1f}%  p={t['Pr(>|t|)']:.1e}")
