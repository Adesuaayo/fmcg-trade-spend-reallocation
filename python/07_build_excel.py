import duckdb, pandas as pd, numpy as np, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

con = duckdb.connect('03-data-clean/trade_spend.duckdb', read_only=True)
d = con.execute("SELECT * FROM mart_panel WHERE model_eligible").df()
d['week']=pd.to_datetime(d.week_end_date)
d['disc_usd']=((d.base_price_filled-d.price).clip(lower=0)*d.units)
Y = d.week.nunique()/52
LIFT={'TPR only':(0.0785,0.0695,0.0875),'Display only':(0.4231,0.4017,0.4447),
      'Feature only':(0.5402,0.5064,0.5748),'Feature + display':(1.0243,0.9779,1.0717)}
KEY={'TPR only':'TPR only','Display only':'display only','Feature only':'feature only','Feature + display':'feature+display'}
rows=[]
for lbl,k in KEY.items():
    s=d[d.promo_state==k]
    rows.append([lbl, len(s)/Y, s.units.sum()/Y, s.spend.sum()/Y, s.disc_usd.sum()/Y,
                 s.price.mean(), s.base_price_filled.mean(), *LIFT[lbl]])
A=pd.DataFrame(rows, columns=['Mechanic','Events','Units','Revenue','Discount','AvgPrice','AvgBase','Lift','LiftLo','LiftHi'])
t=d[d.promo_state=='TPR only']
TPR_EVENTS, TPR_UNITS, TPR_DISC = len(t)/Y, t.units.sum()/Y, t.disc_usd.sum()/Y
TPR_BASE, TPR_PRICE = t.base_price_filled.mean(), t.price.mean()
D0, D0LO, D0HI = 0.2755, 0.2539, 0.2975
TOT_REV = d.spend.sum()/Y

# ---------- styling ----------
ARIAL=lambda **k: Font(name='Arial', **k)
H1=ARIAL(size=14,bold=True,color='15242E'); H2=ARIAL(size=11,bold=True,color='FFFFFF')
NORM=ARIAL(size=10); BOLD=ARIAL(size=10,bold=True)
INPUT=ARIAL(size=10,color='0000FF'); XLINK=ARIAL(size=10,color='008000')
NOTE=ARIAL(size=9,color='595959',italic=True)
HDRFILL=PatternFill('solid',fgColor='15242E'); KEYFILL=PatternFill('solid',fgColor='FFFF00')
BANDFILL=PatternFill('solid',fgColor='F6F7F4')
thin=Side(style='thin',color='BFBFBF'); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
USD='$#,##0;($#,##0);-'; USD2='$#,##0.00;($#,##0.00);-'; PCT='0.0%'; NUM='#,##0'; MULT='0.0x'

wb=Workbook(); wb.remove(wb.active)

def head(ws,title,sub):
    ws['A1']=title; ws['A1'].font=H1
    ws['A2']=sub; ws['A2'].font=NOTE
    ws.freeze_panes='A5'
def hdrrow(ws,r,vals,widths=None):
    for i,v in enumerate(vals,1):
        c=ws.cell(r,i,v); c.font=H2; c.fill=HDRFILL; c.alignment=Alignment(horizontal='center',wrap_text=True); c.border=BOX
    if widths:
        for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w

# ================= NOTES =================
ws=wb.create_sheet('Notes'); head(ws,'Trade spend reallocation model','Case 3. Built for the Head of Trade Marketing.')
notes=[('Data source','dunnhumby Source Files, "Breakfast at the Frat". Published by dunnhumby as a representation of real retail data, not raw client data.'),
 ('Grain','One row per store, product and week. 524,950 rows, 156 weeks, 14 Jan 2009 to 4 Jan 2012.'),
 ('Coverage','77 stores in TX, OH, KY, IN. 55 products, 17 manufacturers, 4 categories.'),
 ('Refresh date',dt.date.today().isoformat()),
 ('Built from','03-data-clean/trade_spend.duckdb, table mart_panel, rows where model_eligible is true (524,913 of 524,950).'),
 ('Annualisation','All volume and money figures divided by 3.00 years (156 weeks / 52).'),
 ('',''),
 ('LIMITATION 1','No cost of goods exists in the data. Gross margin is an assumption on the Assumptions sheet and is the largest single assumption in this model.'),
 ('LIMITATION 2','No display or circular fee exists in the data. It is handled as a break-even, not a guess. See the Scenario sheet.'),
 ('LIMITATION 3','Promotion is not randomly assigned. Lift estimates come from a product-week and store-product fixed effects design. A placebo test still shows residual selection that inflates display and deflates TPR, so the gap between them is narrower than the point estimates.'),
 ('LIMITATION 4','Feature and feature + display are weakly identified: circulars run chain-wide, leaving only 198 and 181 product-weeks with both arms. Treat those two as indicative.'),
 ('LIMITATION 5','Bag snacks price elasticity is not credibly identified and is excluded from all elasticity conclusions.'),
 ('LIMITATION 6','Data is 2009 to 2012, United States. Not current, and not Nigeria.'),
 ('',''),
 ('Change log','2026-11-27 v1.0 built from Stage 5 estimates and Stage 6 quantification.'),
 ('Colour key','Blue text = input you may change. Black = formula. Green = link to another sheet. Yellow fill = key assumption.')]
r=5
for k,v in notes:
    ws.cell(r,1,k).font=BOLD; c=ws.cell(r,2,v); c.font=NORM; c.alignment=Alignment(wrap_text=True,vertical='top'); r+=1
ws.column_dimensions['A'].width=16; ws.column_dimensions['B'].width=115
for rr in range(5,r): ws.row_dimensions[rr].height=30

# ================= ASSUMPTIONS =================
ws=wb.create_sheet('Assumptions'); head(ws,'Assumptions','One input per cell. Blue text is editable. Yellow fill marks the drivers that change the answer.')
hdrrow(ws,5,['Driver','Value','Unit','Source','Date'],[38,14,12,56,12])
rows_a=[('Scenario (Base / Low / High)','Base','text','Switches which lift estimate the model uses','2026-11-27'),
 ('Gross margin rate',0.35,'% of price','ASSUMPTION. No cost of goods in the data. Test 20% to 50%.','2026-11-27'),
 ('Display fee per store-product-week',0,'USD','ASSUMPTION. Not in the data. Compare the break-even on Scenario!B22 with your rate card.','2026-11-27'),
 ('Units per case',12,'units','ASSUMPTION. Used only to convert a per-case allowance into a per-event cost.','2026-11-27'),
 ('Display lift, no price cut',D0,'%','Stage 5 spec D, product-week and store-product fixed effects','2026-11-27'),
 ('   lower bound',D0LO,'%','95% CI','2026-11-27'),
 ('   upper bound',D0HI,'%','95% CI','2026-11-27'),
 ('Weeks in the data',156,'weeks','dh Transaction Data','2026-11-27'),
 ('Years annualised',round(Y,4),'years','=156/52','2026-11-27')]
r=6
for n,v,u,s,dte in rows_a:
    ws.cell(r,1,n).font=BOLD
    c=ws.cell(r,2,v); c.font=INPUT; c.border=BOX
    if isinstance(v,float) and v<1.5 and n!='Years annualised': c.number_format=PCT
    elif n.startswith('Display fee'): c.number_format=USD2
    if n in ('Gross margin rate','Display fee per store-product-week','Scenario (Base / Low / High)'): c.fill=KEYFILL
    ws.cell(r,3,u).font=NORM; ws.cell(r,4,s).font=NOTE; ws.cell(r,5,dte).font=NORM
    r+=1
ws['B6'].number_format='General'
ASM={'scen':'Assumptions!$B$6','gm':'Assumptions!$B$7','fee':'Assumptions!$B$8','case':'Assumptions!$B$9',
     'd0':'Assumptions!$B$10','d0lo':'Assumptions!$B$11','d0hi':'Assumptions!$B$12','yrs':'Assumptions!$B$14'}

# ================= DATA =================
ws=wb.create_sheet('Data'); head(ws,'Observed actuals, annualised','Computed from the warehouse. Discount is observed, not assumed. Do not edit.')
hdrrow(ws,5,['Mechanic','Events / yr','Units / yr','Revenue / yr','Discount given / yr','Avg shelf price','Avg base price','Lift (base)','Lift (low)','Lift (high)'],
       [19,12,12,14,18,14,14,11,11,11])
for i,row in A.iterrows():
    r=6+i
    ws.cell(r,1,row.Mechanic).font=BOLD
    for j,(v,fmt) in enumerate([(row.Events,NUM),(row.Units,NUM),(row.Revenue,USD),(row.Discount,USD),
                                (row.AvgPrice,USD2),(row.AvgBase,USD2),(row.Lift,PCT),(row.LiftLo,PCT),(row.LiftHi,PCT)],2):
        c=ws.cell(r,j,float(v)); c.number_format=fmt; c.font=NORM; c.border=BOX
ws.cell(10,1,'Total').font=BOLD
for j,fmt in [(2,NUM),(3,NUM),(4,USD),(5,USD)]:
    c=ws.cell(10,j,f"=SUM({get_column_letter(j)}6:{get_column_letter(j)}9)"); c.number_format=fmt; c.font=BOLD; c.border=BOX
ws.cell(12,1,'Total category revenue / yr').font=BOLD
c=ws.cell(12,2,float(TOT_REV)); c.number_format=USD; c.font=NORM
ws.cell(13,1,'Discount as % of gross').font=BOLD
c=ws.cell(13,2,"=E10/(D10+E10)"); c.number_format=PCT; c.font=NORM
ws.cell(15,1,'TPR block, for the Scenario sheet').font=BOLD
for i,(lbl,val,fmt) in enumerate([('TPR events / yr',TPR_EVENTS,NUM),('TPR units / yr',TPR_UNITS,NUM),
                                  ('TPR discount / yr',TPR_DISC,USD),('TPR avg base price',TPR_BASE,USD2),
                                  ('TPR avg shelf price',TPR_PRICE,USD2)],0):
    ws.cell(16+i,1,lbl).font=NORM; c=ws.cell(16+i,2,float(val)); c.number_format=fmt; c.font=NORM; c.border=BOX

# ================= UNIT ECONOMICS =================
ws=wb.create_sheet('Unit economics'); head(ws,'Unit economics by mechanic','Cost per incremental unit, and the lift each mechanic would need to recover its own discount.')
hdrrow(ws,5,['Mechanic','Lift used','Units / yr','Baseline units / yr','Incremental units / yr',
             'Discount / yr','Cost per incremental unit','Unit sells for','Verdict',
             'Lift needed to break even','Shortfall'],[19,10,12,15,16,14,16,13,17,16,10])
for i in range(4):
    r=6+i; dr=6+i
    ws.cell(r,1,f"=Data!A{dr}").font=XLINK
    ws.cell(r,2,f'=IF({ASM["scen"]}="Low",Data!I{dr},IF({ASM["scen"]}="High",Data!J{dr},Data!H{dr}))').number_format=PCT
    ws.cell(r,3,f"=Data!C{dr}").number_format=NUM
    ws.cell(r,4,f"=C{r}/(1+B{r})").number_format=NUM
    ws.cell(r,5,f"=C{r}-D{r}").number_format=NUM
    ws.cell(r,6,f"=Data!E{dr}").number_format=USD
    ws.cell(r,7,f"=IFERROR(F{r}/E{r},0)").number_format=USD2
    ws.cell(r,8,f"=Data!F{dr}").number_format=USD2
    ws.cell(r,9,f'=IF(G{r}>H{r},"Destroys value","Viable")')
    ws.cell(r,10,f"=IFERROR(F{r}/(H{r}*{ASM['gm']})/D{r},0)").number_format=PCT
    ws.cell(r,11,f"=IFERROR(J{r}/B{r},0)").number_format=MULT
    for j in range(1,12):
        ws.cell(r,j).border=BOX
        if ws.cell(r,j).font.color is None or ws.cell(r,j).font.name is None: ws.cell(r,j).font=NORM
ws.cell(11,1,'Reading this sheet').font=BOLD
for i,txt in enumerate(['Cost per incremental unit is the observed discount divided by the incremental units the lift implies. It needs no margin assumption.',
  'Compare column G against column H. Paying more per extra unit than the unit sells for destroys value whatever the margin.',
  'Column J is the lift each mechanic would need just to recover its own discount at the gross margin on the Assumptions sheet.',
  'A shelf tag is free, so TPR cost is fully observed. Display and feature also carry a retailer fee that is not in this data, so their costs here are understated.']):
    ws.cell(12+i,1,txt).font=NOTE

# ================= SCENARIO =================
ws=wb.create_sheet('Scenario'); head(ws,'Recommendation: convert TPR events to displays with no price cut',
    'Every figure traces to Data or Assumptions. Change the yellow cells on Assumptions to test it.')
def line(r,lbl,formula,fmt,bold=False,fill=None):
    ws.cell(r,1,lbl).font=BOLD if bold else NORM
    c=ws.cell(r,2,formula); c.number_format=fmt; c.font=BOLD if bold else NORM; c.border=BOX
    if fill: c.fill=fill
ws.cell(5,1,'Today').font=H2; ws.cell(5,1).fill=HDRFILL; ws.cell(5,2,'').fill=HDRFILL
line(6,'TPR events per year','=Data!B16',NUM)
line(7,'Units sold under TPR','=Data!B17',NUM)
line(8,'Lift from TPR',f'=\'Unit economics\'!B6',PCT)
line(9,'Baseline units, no promotion','=B7/(1+B8)',NUM)
line(10,'Discount given away','=Data!B18',USD)
ws.cell(12,1,'If converted to display with no price cut').font=H2; ws.cell(12,1).fill=HDRFILL; ws.cell(12,2,'').fill=HDRFILL
line(13,'Display lift, no price cut',f'=IF({ASM["scen"]}="Low",{ASM["d0lo"]},IF({ASM["scen"]}="High",{ASM["d0hi"]},{ASM["d0"]}))',PCT)
line(14,'Units under display','=B9*(1+B13)',NUM)
line(15,'Extra units gained','=B14-B7',NUM)
line(16,'Units revert to base price','=Data!B19',USD2)
ws.cell(18,1,'Benefit').font=H2; ws.cell(18,1).fill=HDRFILL; ws.cell(18,2,'').fill=HDRFILL
line(19,'Margin on extra units',f'=B15*B16*{ASM["gm"]}',USD)
line(20,'Discount released','=B10',USD)
line(21,'Total annual benefit','=B19+B20',USD,bold=True,fill=BANDFILL)
line(22,'Break-even display fee per event','=B21/B6',USD2,bold=True,fill=KEYFILL)
line(23,'Display fee entered on Assumptions',f'={ASM["fee"]}',USD2)
line(24,'Cost of the display programme','=B23*B6',USD)
line(25,'NET ANNUAL BENEFIT','=B21-B24',USD,bold=True,fill=BANDFILL)
line(26,'Does it pay?','=IF(B25>0,"YES at the fee entered","NO at the fee entered")','General',bold=True)
ws.cell(28,1,'Per-case comparison').font=BOLD
line(29,'Units per TPR event','=B7/B6',NUM)
line(30,'Cases per event',f'=B29/{ASM["case"]}',"0.00")
line(31,'Break-even allowance per case','=IFERROR(B22/B30,0)',USD2)
ws.cell(33,1,'Published per-case display allowances run about $0.25 to $0.75 per case. Flat end-cap fees run far higher.').font=NOTE
ws.cell(34,1,'Compare B31 and B22 with your own rate card before acting. This is the one number the data cannot supply.').font=NOTE
ws.column_dimensions['A'].width=40; ws.column_dimensions['B'].width=18

# ================= SENSITIVITY =================
ws=wb.create_sheet('Sensitivity'); head(ws,'Net annual benefit','Rows: gross margin. Columns: display fee per store-product-week. Recomputed, not linked to the scenario switch.')
fees=[0,5,10,12.5,15,17.5,20,25]; gms=[0.20,0.25,0.30,0.35,0.40,0.45,0.50]
ws.cell(5,1,'Gross margin').font=H2; ws.cell(5,1).fill=HDRFILL
for j,f in enumerate(fees,2):
    c=ws.cell(5,j,f); c.font=H2; c.fill=HDRFILL; c.number_format=USD2; c.alignment=Alignment(horizontal='center')
for i,gm in enumerate(gms):
    r=6+i
    c=ws.cell(r,1,gm); c.number_format=PCT; c.font=BOLD; c.fill=BANDFILL; c.border=BOX
    for j,f in enumerate(fees,2):
        cell=ws.cell(r,j,f"=(Scenario!$B$15*Scenario!$B$16*$A{r})+Scenario!$B$20-({get_column_letter(j)}$5*Scenario!$B$6)")
        cell.number_format=USD; cell.font=NORM; cell.border=BOX
ws.cell(14,1,'The break-even fee sits between the last positive and first negative column in each row.').font=NOTE
ws.cell(15,1,'Note how little the answer moves across the margin range: most of the benefit is the discount released, not the extra volume.').font=NOTE
ws.column_dimensions['A'].width=14
for j in range(2,len(fees)+2): ws.column_dimensions[get_column_letter(j)].width=13

wb.save('06-excel/trade-spend-model.xlsx')
print("workbook written")
