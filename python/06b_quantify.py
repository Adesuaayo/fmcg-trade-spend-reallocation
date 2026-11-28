import duckdb, pandas as pd, numpy as np
pd.set_option('display.width',210)
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date)
d['disc_usd']=((d.base_price_filled-d.price).clip(lower=0)*d.units)
Y = d.week.nunique()/52

LIFT = {'TPR only':0.0785,'display only':0.4231,'feature only':0.5402,'feature+display':1.0243}
CI   = {'TPR only':(0.0695,0.0875),'display only':(0.4017,0.4447),
        'feature only':(0.5064,0.5748),'feature+display':(0.9779,1.0717)}

print("=== UNIT ECONOMICS BY MECHANIC (annualised; discount is observed, not assumed) ===")
rows=[]
for m,l in LIFT.items():
    s=d[d.promo_state==m]
    u, disc, rev = s.units.sum()/Y, s.disc_usd.sum()/Y, s.spend.sum()/Y
    inc = u*(1-1/(1+l))
    rows.append(dict(mechanic=m, events_yr=len(s)/Y, units_yr=u, incr_units_yr=inc,
                     discount_yr=disc, cost_per_incr_unit=disc/inc,
                     avg_price=s.price.mean(), lift=l))
r=pd.DataFrame(rows).set_index('mechanic')
print(r[['events_yr','units_yr','incr_units_yr','discount_yr','cost_per_incr_unit','avg_price']].round(2).to_string())
print("\n  Read the last two columns together. Cost per incremental unit against what the unit sells for:")
for m in r.index:
    print(f"    {m:16} ${r.loc[m,'cost_per_incr_unit']:>6.2f} to sell one more unit priced at ${r.loc[m,'avg_price']:.2f}"
          f"   -> {'VALUE DESTROYING' if r.loc[m,'cost_per_incr_unit']>r.loc[m,'avg_price'] else 'viable'}")
print("\n  Note the asymmetry: TPR carries no retailer fee (a shelf tag is free), so its cost is")
print("  fully observed. Display and feature also carry a fee that is not in the data, so their")
print("  costs above are understated. That makes the TPR comparison conservative.")

print("\n=== BREAK-EVEN: what lift would each mechanic need to pay for its own discount? ===")
for gm in [0.25,0.35,0.45]:
    print(f"\n  at {gm:.0%} gross margin:")
    for m in r.index:
        s=d[d.promo_state==m]; base_u=(s.units.sum()/Y)/(1+LIFT[m])
        need = (s.disc_usd.sum()/Y)/(s.price.mean()*gm)/base_u
        print(f"    {m:16} needs {need:>6.1%} lift; actually delivers {LIFT[m]:>6.1%}"
              f"  -> shortfall x{need/LIFT[m]:.1f}" if need>LIFT[m] else
              f"    {m:16} needs {need:>6.1%} lift; delivers {LIFT[m]:>6.1%}  -> PAYS")

print("\n" + "="*96)
print("THE RECOMMENDATION: convert TPR-only events to display with no price cut")
print("="*96)
t=d[d.promo_state=='TPR only']
ev, u_now, disc_now = len(t)/Y, t.units.sum()/Y, t.disc_usd.sum()/Y
base_u = u_now/(1+LIFT['TPR only'])
price = t.price.mean(); base_price = t.base_price_filled.mean()
L_D0 = 0.2755   # display, no price cut (Stage 5 spec D)
u_new = base_u*(1+L_D0)
print(f"  TPR events per year            : {ev:,.0f}")
print(f"  baseline units (no promo)      : {base_u:,.0f}")
print(f"  units today under TPR          : {u_now:,.0f}  (+{LIFT['TPR only']:.1%})")
print(f"  units if converted to display  : {u_new:,.0f}  (+{L_D0:.1%})")
print(f"  extra units gained             : {u_new-u_now:,.0f}")
print(f"  discount dollars released      : ${disc_now:,.0f}")
print(f"  units now sell at base price   : ${base_price:.2f} instead of ${price:.2f}")

print("\n  SENSITIVITY: net annual benefit and break-even display fee")
hdr=f"  {'gross margin':>13} | {'margin on extra units':>21} | {'discount released':>18} | {'total benefit':>13} | {'break-even fee/event':>20}"
print(hdr); print("  "+"-"*(len(hdr)-2))
for gm in [0.20,0.25,0.30,0.35,0.40,0.45,0.50]:
    margin_extra = (u_new-u_now)*base_price*gm
    total = margin_extra + disc_now
    print(f"  {gm:>12.0%} | ${margin_extra:>20,.0f} | ${disc_now:>17,.0f} | ${total:>12,.0f} | ${total/ev:>19.2f}")
print("\n  The break-even fee is what a display would have to cost, per store-product-week,")
print("  for this reallocation to stop paying. Compare it to the retailer's rate card.")

print("\n  LOWER BOUND using the worst corner of both confidence intervals:")
lo_d, hi_t = 0.2539, 0.0875
u_new_lo = base_u*(1+lo_d); u_now_hi = base_u*(1+hi_t)
for gm in [0.25,0.35]:
    tot = (u_new_lo-u_now_hi)*base_price*gm + disc_now
    print(f"    at {gm:.0%} margin, display +{lo_d:.1%} and TPR +{hi_t:.1%}: benefit ${tot:,.0f}, break-even fee ${tot/ev:.2f}")
