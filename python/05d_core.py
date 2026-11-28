import duckdb, pandas as pd, numpy as np, pyfixest as pf, warnings
warnings.filterwarnings('ignore')
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date); d['log_units']=np.log(d.units)
d['upc_week']=d.upc.astype(str)+"_"+d.week_end_date.astype(str)
d['series']=d.store_id.astype(str)+"_"+d.upc.astype(str)
d=d.sort_values(['store_id','upc','week'])
g=d.groupby(['store_id','upc'])
d['disp']=(d.promo_state=='display only').astype(int)
d['disp_lead1']=g['disp'].shift(-1); d['disp_lead2']=g['disp'].shift(-2); d['disp_lag1']=g['disp'].shift(1)
d['tpr']=(d.promo_state=='TPR only').astype(int)
d['tpr_lead1']=g['tpr'].shift(-1)
s=d.dropna(subset=['disp_lead1','disp_lead2','disp_lag1','tpr_lead1'])
print(f"rows with full lead/lag structure: {len(s):,}")

print("\n=== PLACEBO: does NEXT week's display predict THIS week's sales? ===")
print("  If assignment is unrelated to a store's current demand shock, leads should be ~0.")
m=pf.feols("log_units ~ disp + disp_lead1 + disp_lead2 + disp_lag1 | upc_week + store_id",
           data=s, vcov={'CRV1':'series'})
for k,lbl in [('disp','display this week (the effect)'),
              ('disp_lead1','display NEXT week (placebo)'),
              ('disp_lead2','display in 2 weeks (placebo)'),
              ('disp_lag1','display LAST week (carryover)')]:
    t=m.tidy().loc[k]; e,se=t['Estimate'],t['Std. Error']
    print(f"  {lbl:34} {(np.exp(e)-1)*100:+6.2f}%  [{(np.exp(e-1.96*se)-1)*100:+6.2f}, {(np.exp(e+1.96*se)-1)*100:+6.2f}]  p={t['Pr(>|t|)']:.2e}")

print("\n=== same placebo for TPR ===")
m2=pf.feols("log_units ~ tpr + tpr_lead1 | upc_week + store_id", data=s, vcov={'CRV1':'series'})
for k,lbl in [('tpr','TPR this week'),('tpr_lead1','TPR NEXT week (placebo)')]:
    t=m2.tidy().loc[k]; e,se=t['Estimate'],t['Std. Error']
    print(f"  {lbl:34} {(np.exp(e)-1)*100:+6.2f}%  [{(np.exp(e-1.96*se)-1)*100:+6.2f}, {(np.exp(e+1.96*se)-1)*100:+6.2f}]  p={t['Pr(>|t|)']:.2e}")
