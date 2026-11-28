import duckdb, pandas as pd, numpy as np, pyfixest as pf, warnings
warnings.filterwarnings('ignore')
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date); d['log_units']=np.log(d.units)
d['upc_week']=d.upc.astype(str)+"_"+d.week_end_date.astype(str)
d['series']=d.store_id.astype(str)+"_"+d.upc.astype(str)
d=d.sort_values(['store_id','upc','week']); g=d.groupby('series')
for s,n in [('display only','disp'),('TPR only','tpr'),('feature only','feat'),('feature+display','fd')]:
    d[n]=(d.promo_state==s).astype(int)
for n in ['disp','tpr','feat','fd']:
    d[n+'_lead1']=g[n].shift(-1); d[n+'_lag1']=g[n].shift(1)
s=d.dropna(subset=['disp_lead1','tpr_lead1','feat_lead1','fd_lead1','disp_lag1'])
print(f"estimation rows: {len(s):,}\n")

def tab(m, keys, title):
    print(f"--- {title} ---")
    for k,lbl in keys:
        t=m.tidy().loc[k]; e,se=t['Estimate'],t['Std. Error']
        star = '' if t['Pr(>|t|)']>0.05 else '*'
        print(f"  {lbl:32} {(np.exp(e)-1)*100:+7.2f}%  [{(np.exp(e-1.96*se)-1)*100:+7.2f}, {(np.exp(e+1.96*se)-1)*100:+7.2f}]  p={t['Pr(>|t|)']:.1e} {star}")
    print()

print("="*78)
print("SPEC A. previous design: upc-week FE + STORE FE  (store-product demand NOT absorbed)")
print("="*78)
mA=pf.feols("log_units ~ disp + tpr + feat + fd + disp_lead1 + tpr_lead1 | upc_week + store_id",
            data=s, vcov={'CRV1':'series'})
tab(mA,[('disp','display'),('tpr','TPR'),('disp_lead1','PLACEBO display next wk'),('tpr_lead1','PLACEBO TPR next wk')],"with placebo leads")

print("="*78)
print("SPEC B. CORRECTED: upc-week FE + SERIES FE (store x product)")
print("  absorbs persistently strong store-product combinations, which is what")
print("  the lead coefficients were picking up")
print("="*78)
mB=pf.feols("log_units ~ disp + tpr + feat + fd + disp_lead1 + tpr_lead1 | upc_week + series",
            data=s, vcov={'CRV1':'series'})
tab(mB,[('disp','display'),('tpr','TPR'),('feat','feature'),('fd','feature+display'),
        ('disp_lead1','PLACEBO display next wk'),('tpr_lead1','PLACEBO TPR next wk')],"corrected design")

print("="*78)
print("SPEC C. corrected design, clean (no lead terms), all four mechanics")
print("="*78)
mC=pf.feols("log_units ~ disp + tpr + feat + fd | upc_week + series", data=s, vcov={'CRV1':'series'})
tab(mC,[('disp','display only'),('tpr','TPR only'),('feat','feature only'),('fd','feature+display')],"headline estimates")

print("="*78)
print("SPEC D. corrected design, zero-discount promotions only")
print("="*78)
z=s[s.discount_depth.fillna(0)<=0.001]
mD=pf.feols("log_units ~ disp + feat + fd | upc_week + series", data=z, vcov={'CRV1':'series'})
tab(mD,[('disp','display, no price cut'),('feat','feature, no price cut'),('fd','feat+disp, no price cut')],f"n={len(z):,}")
