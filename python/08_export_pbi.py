import duckdb, pandas as pd, numpy as np
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date)
d['disc_usd']=((d.base_price_filled-d.price).clip(lower=0)*d.units)
d['tier_label']=np.where(d.tier_undetermined,'Not determined',d.tier.fillna('Not determined'))
Y=d.week.nunique()/52
OUT='07-dashboard/data/'

LIFT={'TPR only':(0.0785,0.0695,0.0875),'Display only':(0.4231,0.4017,0.4447),
      'Feature only':(0.5402,0.5064,0.5748),'Feature + display':(1.0243,0.9779,1.0717)}
NAIVE={'TPR only':0.1380,'Display only':1.1280,'Feature only':1.0477,'Feature + display':3.5177}
KEY={'TPR only':'TPR only','Display only':'display only','Feature only':'feature only','Feature + display':'feature+display'}
ORDER={'No promotion':0,'TPR only':1,'Display only':2,'Feature only':3,'Feature + display':4}

# 1. weekly fact
f=(d.groupby([d.week.dt.date.rename('week_end_date'),'category','tier_label','promo_state'])
     .agg(units=('units','sum'), revenue=('spend','sum'), discount=('disc_usd','sum'),
          events=('units','size'), households=('households','sum'))
     .reset_index())
f['mechanic']=f.promo_state.replace({'none':'No promotion','display only':'Display only',
    'feature only':'Feature only','feature+display':'Feature + display'})
f['mechanic_sort']=f.mechanic.map(ORDER)
f.drop(columns='promo_state').to_csv(OUT+'fct_weekly.csv',index=False)

# 2. mechanic dimension with the statistics
rows=[]
for lbl,k in KEY.items():
    s=d[d.promo_state==k]
    u=s.units.sum()/Y; disc=s.disc_usd.sum()/Y; l,lo,hi=LIFT[lbl]
    inc=u*(1-1/(1+l)); price=s.price.mean()
    rows.append(dict(mechanic=lbl, mechanic_sort=ORDER[lbl], events_yr=len(s)/Y, units_yr=u,
        revenue_yr=s.spend.sum()/Y, discount_yr=disc, avg_price=price,
        avg_base_price=s.base_price_filled.mean(), avg_discount_pct=s.discount_depth.mean(),
        lift=l, lift_lo=lo, lift_hi=hi, lift_naive=NAIVE[lbl],
        incremental_units_yr=inc, cost_per_incremental_unit=disc/inc,
        destroys_value=int(disc/inc > price)))
m=pd.DataFrame(rows); m.to_csv(OUT+'dim_mechanic.csv',index=False)

# 3. break-even lift by margin
bк=[]
for lbl,k in KEY.items():
    s=d[d.promo_state==k]; l=LIFT[lbl][0]
    base=(s.units.sum()/Y)/(1+l)
    for gm in [0.20,0.25,0.30,0.35,0.40,0.45,0.50]:
        need=(s.disc_usd.sum()/Y)/(s.price.mean()*gm)/base
        bк.append(dict(mechanic=lbl,mechanic_sort=ORDER[lbl],gross_margin=gm,
                       lift_needed=need,lift_delivered=l,shortfall=need/l))
pd.DataFrame(bк).to_csv(OUT+'stat_breakeven.csv',index=False)

# 4. scenario constants
t=d[d.promo_state=='TPR only']
pd.DataFrame([dict(metric='TPR events per year',value=len(t)/Y),
  dict(metric='TPR units per year',value=t.units.sum()/Y),
  dict(metric='TPR discount per year',value=t.disc_usd.sum()/Y),
  dict(metric='TPR avg base price',value=t.base_price_filled.mean()),
  dict(metric='TPR avg shelf price',value=t.price.mean()),
  dict(metric='TPR lift',value=0.0785),
  dict(metric='Display lift no price cut',value=0.2755),
  dict(metric='Display lift no price cut low',value=0.2539),
  dict(metric='Display lift no price cut high',value=0.2975),
  dict(metric='Total category revenue per year',value=d.spend.sum()/Y),
  dict(metric='Total discount per year',value=d.disc_usd.sum()/Y),
  dict(metric='Units per case assumed',value=12),
 ]).to_csv(OUT+'stat_scenario.csv',index=False)

# 5. product detail
p=(d.groupby(['category','sub_category','manufacturer','description'])
     .agg(units_yr=('units',lambda x: x.sum()/Y), revenue_yr=('spend',lambda x: x.sum()/Y),
          discount_yr=('disc_usd',lambda x: x.sum()/Y), promo_share=('promoted','mean'))
     .reset_index())
p.to_csv(OUT+'dim_product.csv',index=False)

# 6. elasticity
pd.DataFrame([dict(category='FROZEN PIZZA',elasticity=-2.156,identified=1),
  dict(category='COLD CEREAL',elasticity=-1.467,identified=1),
  dict(category='ORAL HYGIENE PRODUCTS',elasticity=-0.932,identified=1),
  dict(category='BAG SNACKS',elasticity=0.227,identified=0)]).to_csv(OUT+'stat_elasticity.csv',index=False)

for f_ in ['fct_weekly','dim_mechanic','stat_breakeven','stat_scenario','dim_product','stat_elasticity']:
    df=pd.read_csv(OUT+f_+'.csv'); print(f"  {f_:18} {len(df):>6,} rows  {len(df.columns)} cols")
