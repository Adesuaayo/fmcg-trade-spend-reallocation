exec(open('python/09_mockups.py').read().split('# ---------------- PAGE 1')[0])
fig=page("What this analysis can and cannot tell you",
         "Page 5 of 5  ·  Method and limitations  ·  Carried on the report, not in a footnote","TRADE SPEND REVIEW")

ax=fig.add_axes([.028,.46,.46,.38]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.05,.91,"HOW THE ESTIMATES WERE IDENTIFIED",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
steps=[("1","No controls","Display looked worth +113%. Confuses the mechanic with which products get promoted."),
       ("2","Product-week and store effects","Compares stores inside the same product-week. Display fell to +53%."),
       ("3","Placebo test","Next week's display predicted +12.6% this week. It cannot. So step 2 was still biased."),
       ("4","Product-week and store-product effects","Absorbs persistently strong store-products. Placebo halved to +6.6%.")]
yy=.76
for n,t,d in steps:
    ax.add_patch(plt.Circle((.075,yy+.012),.021,color=TEAL,transform=ax.transAxes,clip_on=False))
    ax.text(.075,yy+.012,n,fontsize=8.5,color='white',ha='center',va='center',weight='bold',transform=ax.transAxes)
    ax.text(.14,yy+.03,t,fontsize=9.5,color=INK,weight='bold',transform=ax.transAxes)
    for i,line in enumerate([d[:46],d[46:]]):
        if line: ax.text(.14,yy-.012-i*.042,line.strip(),fontsize=8.5,color=MUTED,transform=ax.transAxes)
    yy-=.175
ax.text(.05,.055,"The placebo does not reach zero. Residual bias flatters display",fontsize=8.8,color=RUST,weight='bold',transform=ax.transAxes)
ax.text(.05,.012,"and penalises the price cut, so the true gap is narrower.",fontsize=8.8,color=RUST,weight='bold',transform=ax.transAxes)

ax=fig.add_axes([.512,.46,.46,.38]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.045,.91,"LIMITATIONS",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
lims=["No cost of goods in the data. Gross margin is an assumption, tested from 20% to 50%.",
      "No display or circular fee in the data. Handled as a break-even, not a guess.",
      "Circulars run chain-wide, leaving only 198 product-weeks with both arms. Feature numbers are indicative.",
      "Bag snacks price elasticity is not credibly identified and is excluded from every elasticity conclusion.",
      "Two stores carry contradictory price-tier labels and are excluded from tier conclusions only.",
      "Data is 2009 to 2012, one United States retailer, four categories. Not current."]
y2=.79
for i,t in enumerate(lims):
    ax.text(.045,y2,"•",fontsize=11,color=RUST,transform=ax.transAxes)
    w=[t[:58],t[58:]]
    for j,line in enumerate(w):
        if line: ax.text(.085,y2-j*.042,line.strip(),fontsize=8.8,color=INK,transform=ax.transAxes)
    y2-=.115 if len(t)<=58 else .135

ax=fig.add_axes([.028,.075,.944,.30]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.02,.87,"WHAT WOULD CHANGE THE ANSWER",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
fals=[("The placebo not closing","The display lead is still +6.6%. A better design that drove the effect down toward it would make this mostly selection."),
      ("Display as a proxy for stock","If displays get built when extra stock arrives, the effect is availability, not visibility. No inventory field exists here. This is the most plausible rival explanation."),
      ("The fee structure","Per-case allowances make the recommendation pass by more than tenfold. Flat end-cap fees sink it. The data cannot say which applies.")]
y3=.68
for t,d in fals:
    ax.text(.02,y3,t,fontsize=9.5,color=INK,weight='bold',transform=ax.transAxes)
    chunks=[d[:95],d[95:]]
    for j,c in enumerate(chunks):
        if c: ax.text(.02,y3-.115-j*.105,c.strip(),fontsize=9,color=MUTED,transform=ax.transAxes)
    y3-=.30
fig.text(.028,.035,"Source: dunnhumby Source Files, Breakfast at the Frat. 524,950 store-product-weeks, 77 stores, 55 products, 14 Jan 2009 to 4 Jan 2012. "
         "dunnhumby publishes this as a representation of real retail data, not raw client data.",fontsize=8,color=MUTED)
plt.savefig('07-dashboard/design/page-5-method-and-limitations.png',facecolor=PAPER); plt.close()
print("page 5 written")
