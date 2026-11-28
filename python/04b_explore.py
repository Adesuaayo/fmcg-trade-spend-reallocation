import duckdb, pandas as pd, numpy as np
from scipy import stats
con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week'] = pd.to_datetime(d.week_end_date)
base = d[~d.promoted].groupby(['store_id','upc']).units.mean().rename('base_units')
d = d.join(base, on=['store_id','upc'])
d = d[d.base_units.notna() & (d.base_units>0)]
d['rel'] = d.units/d.base_units

print("=== POST-PROMOTION DIP: tested, not eyeballed ===")
s = d.sort_values(['store_id','upc','week']).copy()
s['prev_promo'] = s.groupby(['store_id','upc']).promoted.shift(1)
q = s[~s.promoted & s.prev_promo.notna()]
a = q[q.prev_promo==True].rel; b = q[q.prev_promo==False].rel
u = stats.mannwhitneyu(a, b, alternative='two-sided')
print(f"  after promo  n={len(a):,} median={a.median():.3f} mean={a.mean():.3f}")
print(f"  after no-promo n={len(b):,} median={b.median():.3f} mean={b.mean():.3f}")
print(f"  Mann-Whitney p={u.pvalue:.2e}; difference in medians = {a.median()-b.median():+.3f}")
print(f"  -> direction: {'HIGHER' if a.median()>b.median() else 'LOWER'} after a promotion, i.e. no pull-forward dip")

print("\n=== CANNIBALISATION within category-store-week ===")
d['other_promo'] = (d.groupby(['store_id','category','week']).promoted.transform('sum') - d.promoted.astype(int))
d['n_other'] = d.groupby(['store_id','category','week']).upc.transform('count') - 1
un = d[(~d.promoted) & (d.n_other>0)].copy()
un['any_other'] = un.other_promo > 0
g = un.groupby('any_other').rel.agg(['size','median','mean'])
print(g.round(3).to_string())
x = un[un.any_other].rel; y = un[~un.any_other].rel
print(f"  Mann-Whitney p={stats.mannwhitneyu(x,y,alternative='two-sided').pvalue:.2e}; median diff={x.median()-y.median():+.3f}")
print("  by number of other promoted items in the same category/store/week:")
print(un.assign(k=un.other_promo.clip(upper=4)).groupby('k').rel.agg(['size','median']).round(3).to_string())

print("\n=== THE KEY COMPARISON, stated precisely ===")
tpr = d[d.promo_state=='TPR only']
dz  = d[(d.promo_state=='display only') & (d.discount_depth<=0.001)]
print(f"  TPR only            : n={len(tpr):,}  median lift={tpr.rel.median():.3f}  mean discount={tpr.discount_depth.mean():.1%}")
print(f"  display, no discount: n={len(dz):,}  median lift={dz.rel.median():.3f}  mean discount={dz.discount_depth.mean():.1%}")
print(f"  Mann-Whitney p={stats.mannwhitneyu(tpr.rel, dz.rel, alternative='two-sided').pvalue:.2e}")
