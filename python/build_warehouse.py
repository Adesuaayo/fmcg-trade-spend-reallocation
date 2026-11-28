"""Case 3: build the DuckDB warehouse from the dunnhumby workbook.
Raw -> staging -> marts. Emits row counts for the cleaning log."""
import sys, json, pathlib, duckdb, pandas as pd

XLSX = sys.argv[1]
OUT  = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "03-data-clean")
OUT.mkdir(parents=True, exist_ok=True)
SQL  = pathlib.Path("04-sql")

def sheet(name):
    df = pd.read_excel(XLSX, sheet_name=name, header=1).dropna(how="all")
    return df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]

log = {}
con = duckdb.connect(str(OUT / "trade_spend.duckdb"))

raw_tx       = sheet("dh Transaction Data")
raw_stores   = sheet("dh Store Lookup")
raw_products = sheet("dh Products Lookup")
log["raw"] = {"transactions": len(raw_tx), "store_lookup_rows": len(raw_stores),
              "store_ids": int(raw_stores.STORE_ID.nunique()),
              "product_lookup_rows": len(raw_products)}

con.register("raw_tx", raw_tx); con.register("raw_stores", raw_stores)
con.register("raw_products", raw_products)
con.execute("CREATE OR REPLACE TABLE raw_tx AS SELECT * FROM raw_tx")
con.execute("CREATE OR REPLACE TABLE raw_stores AS SELECT * FROM raw_stores")
con.execute("CREATE OR REPLACE TABLE raw_products AS SELECT * FROM raw_products")

con.execute(SQL.joinpath("02_staging.sql").read_text())

q = lambda s: con.execute(s).fetchone()[0]
log["staging"] = {
    "stg_tx_rows":            q("SELECT COUNT(*) FROM stg_tx_final"),
    "stg_stores":             q("SELECT COUNT(*) FROM stg_stores"),
    "stores_tier_undetermined": q("SELECT COUNT(*) FROM stg_stores WHERE tier_undetermined"),
    "stg_products":           q("SELECT COUNT(*) FROM stg_products"),
    "products_never_transacted": q("SELECT COUNT(*) FROM stg_products WHERE never_transacted"),
}
log["rules"] = {
    "R5 price_invalid":            q("SELECT COUNT(*) FROM stg_tx_final WHERE price_invalid"),
    "R6 base_price_filled":        q("SELECT COUNT(*) FROM stg_tx_final WHERE base_price IS NULL AND base_price_filled IS NOT NULL"),
    "R6 base_price_unrecoverable": q("SELECT COUNT(*) FROM stg_tx_final WHERE base_price_unrecoverable"),
    "R7 price_above_base":         q("SELECT COUNT(*) FROM stg_tx_final WHERE price_above_base"),
    "R7 price_above_base_10pc":    q("SELECT COUNT(*) FROM stg_tx_final WHERE price_above_base_10pc"),
    "R9 visits_exceed_units":      q("SELECT COUNT(*) FROM stg_tx_final WHERE visits_exceed_units"),
    "R10 zero_units":              q("SELECT COUNT(*) FROM stg_tx_final WHERE zero_units"),
    "R12 model_eligible":          q("SELECT COUNT(*) FROM stg_tx_final WHERE model_eligible"),
    "R12 model_excluded":          q("SELECT COUNT(*) FROM stg_tx_final WHERE NOT model_eligible"),
}
log["validation"] = {
    "row_count_preserved":   log["raw"]["transactions"] == log["staging"]["stg_tx_rows"],
    "duplicate_keys":        q("SELECT COUNT(*) FROM (SELECT week_end_date, store_id, upc FROM stg_tx_final GROUP BY 1,2,3 HAVING COUNT(*)>1)"),
    "store_join_failures":   q("SELECT COUNT(*) FROM stg_tx_final t LEFT JOIN stg_stores s USING(store_id) WHERE s.store_id IS NULL"),
    "product_join_failures": q("SELECT COUNT(*) FROM stg_tx_final t LEFT JOIN stg_products p USING(upc) WHERE p.upc IS NULL"),
    "spend_reconciles":      q("SELECT COUNT(*) FROM stg_tx_final WHERE NOT price_invalid AND ABS(spend - units*price) > 0.01"),
    "discount_negative":     q("SELECT COUNT(*) FROM stg_tx_final WHERE discount_depth < 0"),
    "promo_states":          q("SELECT COUNT(DISTINCT promo_state) FROM stg_tx_final"),
}
con.execute("""CREATE OR REPLACE TABLE mart_panel AS
  SELECT t.*, s.tier, s.tier_undetermined, s.state, s.city, s.sales_area_sqft,
         s.avg_weekly_baskets, p.category, p.sub_category, p.manufacturer, p.description
  FROM stg_tx_final t JOIN stg_stores s USING(store_id) JOIN stg_products p USING(upc)""")
log["marts"] = {"mart_panel_rows": q("SELECT COUNT(*) FROM mart_panel")}

con.execute(f"COPY mart_panel TO '{OUT/'mart_panel.parquet'}' (FORMAT PARQUET)")
(OUT / "pipeline_counts.json").write_text(json.dumps(log, indent=2))
con.close()
print(json.dumps(log, indent=2))
