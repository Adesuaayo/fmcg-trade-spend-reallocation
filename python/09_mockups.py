import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd, numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle
D='07-dashboard/data/'
INK='#15242E'; RUST='#C0442B'; TEAL='#00897B'; GOLD='#B8860B'; PAPER='#F6F7F4'
MUTED='#15242E99'; RULE='#15242E1F'
RAMP=['#F0C9BE','#DD8A74','#C0442B','#7E2A1B']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':RULE,
                     'axes.labelcolor':INK,'text.color':INK,'xtick.color':MUTED,'ytick.color':MUTED,'text.parse_math':False})
m=pd.read_csv(D+'dim_mechanic.csv').sort_values('mechanic_sort')
f=pd.read_csv(D+'fct_weekly.csv'); f['week_end_date']=pd.to_datetime(f.week_end_date)
sc=pd.read_csv(D+'stat_scenario.csv').set_index('metric').value
be=pd.read_csv(D+'stat_breakeven.csv')

def page(title, sub, tag):
    fig=plt.figure(figsize=(16,9), dpi=100); fig.patch.set_facecolor(PAPER)
    fig.text(.028,.955,title,fontsize=19,weight='bold',color=INK)
    fig.text(.028,.925,sub,fontsize=10.5,color=MUTED)
    fig.text(.972,.957,tag,fontsize=8.5,color=TEAL,ha='right',weight='bold')
    fig.add_artist(plt.Line2D([.028,.972],[.908,.908],color=RULE,lw=1))
    return fig
def card(fig,x,y,w,h,label,value,color=RUST,note=None):
    ax=fig.add_axes([x,y,w,h]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color(RULE)
    ax.text(.06,.70,label.upper(),fontsize=7.5,color=MUTED,weight='bold',transform=ax.transAxes)
    ax.text(.06,.30,value,fontsize=21,color=color,weight='bold',transform=ax.transAxes)
    if note: ax.text(.06,.09,note,fontsize=7.5,color=MUTED,transform=ax.transAxes)
    return ax
def panel(fig,x,y,w,h,title):
    ax=fig.add_axes([x,y,w,h]); ax.set_facecolor('white')
    for s in ax.spines.values(): s.set_color(RULE)
    ax.set_title(title,fontsize=10.5,color=INK,loc='left',weight='bold',pad=9)
    ax.tick_params(length=0); ax.grid(axis='y',color=RULE,lw=.8); ax.set_axisbelow(True)
    return ax

# ---------------- PAGE 1 ----------------
fig=page("The trade budget is $1.19m a year, and nearly all of it is price",
         "Page 1 of 5  ·  Where the money goes  ·  Built for the Head of Trade Marketing","TRADE SPEND REVIEW")
for i,(l,v,n) in enumerate([("Category revenue","$9.31m","per year"),("Discount given","$1.19m","per year"),
    ("Share of gross","11.4%","given away"),("Promotion events","49,788","per year"),
    ("Share of weeks promoted","28.5%","of store-product-weeks")]):
    card(fig,.028+i*.19,.775,.172,.105,l,v,RUST if i in(1,2) else INK,n)
ax=panel(fig,.128,.44,.35,.28,"Discount given per year, by mechanic")
b=ax.barh(m.mechanic,m.discount_yr,color=RAMP,height=.6)
for r,v in zip(b,m.discount_yr): ax.text(v+9000,r.get_y()+r.get_height()/2,f"${v/1000:,.0f}k",va='center',fontsize=9,color=INK,weight='bold')
ax.set_xlim(0,760000); ax.invert_yaxis(); ax.set_xticks([])
ax=panel(fig,.525,.44,.447,.28,"Promotion intensity fell by a third over the window")
w=f.groupby('week_end_date').apply(lambda g: g[g.mechanic!='No promotion'].events.sum()/g.events.sum(),include_groups=False)
ax.plot(w.index,w.values*100,color=RUST,lw=1.8)
ax.axhline(w.values[:13].mean()*100,color=MUTED,ls='--',lw=1)
ax.annotate(f"first 13 weeks {w.values[:13].mean()*100:.1f}%", xy=(w.index[6],w.values[:13].mean()*100),
            xytext=(w.index[10],52), fontsize=8.5, color=MUTED,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=.8))
ax.annotate(f"last 13 weeks {w.values[-13:].mean()*100:.1f}%", xy=(w.index[-7],w.values[-13:].mean()*100),
            xytext=(w.index[-58],52), fontsize=8.5, color=RUST, weight="bold",
            arrowprops=dict(arrowstyle="-", color=RUST, lw=.8))
ax.set_ylabel("% of store-product-weeks promoted",fontsize=8.5,color=MUTED); ax.set_ylim(8,58)
ax=panel(fig,.128,.085,.35,.28,"Discount by category, per year")
c=f.groupby('category').discount.sum()/3
c=c.sort_values()
bb=ax.barh([x.title() for x in c.index],c.values,color=INK,alpha=.82,height=.6)
for r,v in zip(bb,c.values): ax.text(v+6000,r.get_y()+r.get_height()/2,f"${v/1000:,.0f}k",va='center',fontsize=9,color=INK,weight='bold')
ax.set_xlim(0,820000); ax.set_xticks([])
ax=fig.add_axes([.525,.085,.447,.28]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.04,.84,"WHAT THIS PAGE SAYS",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
for i,t in enumerate(["Discounting runs at 11.4% of gross revenue, before any","display or circular fee is counted.",
  "","Temporary price reductions and feature+display together","take 66% of the discount budget.",
  "","The retailer already cut promotion intensity by a third","during the window, from 32.5% of weeks to 22.6%."]):
    ax.text(.04,.70-i*.085,t,fontsize=9.5,color=INK if t and not t.startswith(("Disc","The ret")) else INK,transform=ax.transAxes)
plt.savefig('07-dashboard/design/page-1-where-the-money-goes.png',facecolor=PAPER); plt.close()

# ---------------- PAGE 2 ----------------
fig=page("Two thirds of the apparent effect of promotion is selection",
         "Page 2 of 5  ·  What each mechanic actually does  ·  Naive comparison against a like-for-like design","TRADE SPEND REVIEW")
ax=panel(fig,.028,.42,.60,.42,"Lift per promotion: raw comparison against like-for-like")
x=np.arange(len(m)); wdt=.38
ax.bar(x-wdt/2,m.lift_naive*100,wdt,color='#15242E',alpha=.28,label='Raw comparison')
ax.bar(x+wdt/2,m.lift*100,wdt,color=RUST,label='Like-for-like (same product-week, same store-product)')
for i,(n,a) in enumerate(zip(m.lift_naive,m.lift)):
    ax.text(i-wdt/2,n*100+7,f"+{n*100:.0f}%",ha='center',fontsize=9,color=MUTED)
    ax.text(i+wdt/2,a*100+7,f"+{a*100:.0f}%",ha='center',fontsize=9.5,color=RUST,weight='bold')
ax.set_xticks(x); ax.set_xticklabels(m.mechanic,fontsize=9.5,color=INK)
ax.set_ylim(0,400); ax.set_ylabel("% lift in units",fontsize=8.5,color=MUTED)
ax.legend(frameon=False,fontsize=8.5,loc='upper left')
ax=fig.add_axes([.655,.42,.317,.42]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.06,.90,"THE TEST THAT CHANGED THE DESIGN",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
for i,t in enumerate(["A display next week cannot raise sales","this week. So if it predicts them, the",
  "model is measuring the retailer putting","displays where demand already is.","",
  "It did: +12.6%, p < 0.001.","","Adding a store-product effect halved it","to +6.6%. It does not reach zero.",
  "","Residual bias flatters display and","penalises the price cut, so the true gap","is narrower than it looks."]):
    col=RUST if "+12.6%" in t or "+6.6%" in t else INK
    ax.text(.06,.78-i*.058,t,fontsize=9,color=col,weight='bold' if col==RUST else 'normal',transform=ax.transAxes)
ax=panel(fig,.118,.085,.854,.25,"Like-for-like lift with 95% confidence intervals")
y=np.arange(len(m))[::-1]
ax.barh(y,m.lift*100,color=RAMP,height=.55)
ax.errorbar(m.lift*100,y,xerr=[(m.lift-m.lift_lo)*100,(m.lift_hi-m.lift)*100],fmt='none',ecolor=INK,capsize=4,lw=1.3)
for yy,v,lo,hi in zip(y,m.lift*100,m.lift_lo*100,m.lift_hi*100):
    ax.text(v+6,yy,f"+{v:.1f}%   [{lo:.1f}, {hi:.1f}]",va='center',fontsize=9.5,color=INK,weight='bold')
ax.set_yticks(y); ax.set_yticklabels(m.mechanic,fontsize=9.5,color=INK); ax.set_xlim(0,135); ax.set_xticks([])
plt.savefig('07-dashboard/design/page-2-what-each-mechanic-does.png',facecolor=PAPER); plt.close()
print("pages 1-2 written")
