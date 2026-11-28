exec(open('python/09_mockups.py').read().split('# ---------------- PAGE 1')[0])

# ---------------- PAGE 3 ----------------
fig=page("A price cut costs $8.65 to sell one more unit that retails for $2.66",
         "Page 3 of 5  ·  The cost of an incremental unit  ·  Discount is observed in the data, not modelled","TRADE SPEND REVIEW")
ax=panel(fig,.118,.50,.52,.33,"Cost per incremental unit against what the unit sells for")
y=np.arange(len(m))[::-1]
ax.barh(y+.18,m.cost_per_incremental_unit,height=.34,color=RUST,label='Discount cost per extra unit')
ax.barh(y-.18,m.avg_price,height=.34,color=INK,alpha=.30,label='Unit sells for')
for yy,c_,p_ in zip(y,m.cost_per_incremental_unit,m.avg_price):
    ax.text(c_+.14,yy+.18,f"${c_:.2f}",va='center',fontsize=9.5,color=RUST,weight='bold')
    ax.text(p_+.14,yy-.18,f"${p_:.2f}",va='center',fontsize=9,color=MUTED)
ax.set_yticks(y); ax.set_yticklabels(m.mechanic,fontsize=9.5,color=INK); ax.set_xlim(0,10.5); ax.set_xticks([])
ax.legend(frameon=False,fontsize=8.5,loc='lower right')
ax=fig.add_axes([.665,.50,.307,.33]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.07,.88,"READ THESE TWO BARS TOGETHER",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
for i,t in enumerate(["Paying more per extra unit than the unit","sells for destroys value, whatever the",
  "gross margin turns out to be.","","Only the price cut does that, and it does","it by a factor of 3.3.","",
  "A shelf tag is free, so its cost is fully","observed here. Display and feature also","carry a retailer fee that is not in this",
  "data, so their bars are understated."]):
    ax.text(.07,.76-i*.067,t,fontsize=9,color=INK,transform=ax.transAxes)
ax=panel(fig,.118,.085,.854,.31,"Lift each mechanic would need just to recover its own discount, at 35% gross margin")
b35=be[be.gross_margin==.35].sort_values('mechanic_sort')
x=np.arange(len(b35)); wdt=.36
ax.bar(x-wdt/2,b35.lift_needed*100,wdt,color=INK,alpha=.30,label='Lift needed to break even')
ax.bar(x+wdt/2,b35.lift_delivered*100,wdt,color=RUST,label='Lift actually delivered')
for i,(n,a,sh) in enumerate(zip(b35.lift_needed,b35.lift_delivered,b35.shortfall)):
    ax.text(i-wdt/2,n*100+4,f"{n*100:.0f}%",ha='center',fontsize=9,color=MUTED)
    ax.text(i+wdt/2,a*100+4,f"{a*100:.0f}%",ha='center',fontsize=9.5,color=RUST,weight='bold')
    ax.text(i,-22,f"{sh:.1f}x short",ha='center',fontsize=9,color=INK,weight='bold')
ax.set_xticks(x); ax.set_xticklabels(b35.mechanic,fontsize=9.5,color=INK)
ax.set_ylim(-30,215); ax.legend(frameon=False,fontsize=8.5,loc='upper left')
fig.text(.118,.045,"Not one mechanic recovers its own discount at a 35% gross margin. Display, the best of the four, reaches 42% against the 61% it needs.",
         fontsize=9.5,color=INK,style='italic')
plt.savefig('07-dashboard/design/page-3-cost-of-a-unit.png',facecolor=PAPER); plt.close()

# ---------------- PAGE 4 ----------------
fig=page("Convert price cuts into displays: $355,000 a year",
         "Page 4 of 5  ·  The recommendation, with the assumptions you can move  ·  Slider values shown at base case","TRADE SPEND REVIEW")
for i,(l,v,n,c) in enumerate([("Extra units","+76,649","per year",INK),("Discount released","$264,331","per year",RUST),
    ("Margin on extra units","$91,014","at 35% gross margin",INK),("Total annual benefit","$355,345","74% of it is discount released",RUST),
    ("Break-even display fee","$15.07","per store-product-week",GOLD)]):
    card(fig,.028+i*.19,.775,.172,.105,l,v,c,n)
ax=panel(fig,.028,.40,.44,.33,"Where the volume goes")
cats=['Baseline\nno promotion','Today\nprice cut','If converted\ndisplay, no cut']
vals=[sc['TPR units per year']/(1+sc['TPR lift']),sc['TPR units per year'],
      (sc['TPR units per year']/(1+sc['TPR lift']))*(1+sc['Display lift no price cut'])]
bb=ax.bar(cats,vals,color=[INK+'4D',RAMP[1],RUST],width=.55)
for r,v in zip(bb,vals): ax.text(r.get_x()+r.get_width()/2,v+6000,f"{v:,.0f}",ha='center',fontsize=10,color=INK,weight='bold')
ax.set_ylim(0,560000); ax.set_yticks([]); ax.tick_params(labelsize=9)
ax=panel(fig,.50,.40,.472,.33,"Net annual benefit by gross margin and display fee")
fees=[0,5,10,12.5,15,17.5,20,25]; gms=[.20,.25,.30,.35,.40,.45,.50]
ev=sc['TPR events per year']; extra=vals[2]-vals[1]; disc=sc['TPR discount per year']; bp=sc['TPR avg base price']
Z=np.array([[extra*bp*g+disc-fe*ev for fe in fees] for g in gms])
im=ax.imshow(Z,cmap='RdYlGn',aspect='auto',vmin=-200000,vmax=400000)
ax.set_xticks(range(len(fees))); ax.set_xticklabels([f"${f:g}" for f in fees],fontsize=8.5)
ax.set_yticks(range(len(gms))); ax.set_yticklabels([f"{g:.0%}" for g in gms],fontsize=8.5)
for i in range(len(gms)):
    for j in range(len(fees)):
        ax.text(j,i,f"{Z[i,j]/1000:,.0f}k",ha='center',va='center',fontsize=7.6,
                color='white' if abs(Z[i,j])>250000 else INK)
ax.set_xlabel("Display fee per store-product-week",fontsize=8.5,color=MUTED)
ax.set_ylabel("Gross margin",fontsize=8.5,color=MUTED); ax.grid(False)
ax=fig.add_axes([.028,.075,.944,.25]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_color(RULE)
ax.text(.02,.86,"THE ONE THING TO CHECK BEFORE ACTING",fontsize=8,color=TEAL,weight='bold',transform=ax.transAxes)
for i,t in enumerate(["A display costs money and this data does not say how much. The programme pays while a display costs less than $15.07 per store-product-week,",
  "which is $10.16 per case at current volumes.","",
  "Published per-case display allowances run roughly $0.25 to $0.75 per case, so on that structure this passes by more than tenfold.",
  "Flat end-cap fees run far higher and would sink it. Check your own rate card: it is one editable cell in the model."]):
    ax.text(.02,.70-i*.145,t,fontsize=10,color=RUST if "$15.07" in t else INK,transform=ax.transAxes,
            weight='bold' if "$15.07" in t else 'normal')
plt.savefig('07-dashboard/design/page-4-the-recommendation.png',facecolor=PAPER); plt.close()
print("pages 3-4 written")
