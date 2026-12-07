"""Step 2: Cleaning + EDA + KPIs + charts + export for SQL & Power BI."""
import pandas as pd, sqlite3, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
sns.set_theme(style="whitegrid")

df = pd.read_csv("data/amazon_sales_raw.csv", parse_dates=["order_date"])
print("Raw shape:", df.shape)

# ---------- CLEANING ----------
df = df.drop_duplicates()
df["rating"] = df["rating"].fillna(df.groupby("category")["rating"].transform("median"))
df = df[df["list_price"] > 0]

# ---------- FEATURE ENGINEERING ----------
df["selling_price"] = (df["list_price"] * (1 - df["discount_pct"]/100)).round(2)
df["revenue"] = (df["selling_price"] * df["quantity"]).round(2)
df["year"] = df["order_date"].dt.year
df["month"] = df["order_date"].dt.month
df["month_name"] = df["order_date"].dt.strftime("%b")
df["year_month"] = df["order_date"].dt.to_period("M").astype(str)
df["weekday"] = df["order_date"].dt.day_name()
df["discount_band"] = pd.cut(df["discount_pct"], [-1,0,10,20,40,100], labels=["0%","1-10%","11-20%","21-40%","40%+"])
print("Clean shape:", df.shape)
df.to_csv("data/amazon_sales_clean.csv", index=False)   # <-- import THIS in Power BI

# ---------- KPIs (only delivered orders count as revenue) ----------
d = df[df["order_status"]=="Delivered"]
kpi = {
 "Total Revenue": d["revenue"].sum(),
 "Total Orders": d["order_id"].nunique(),
 "Units Sold": d["quantity"].sum(),
 "Avg Order Value": d["revenue"].sum()/d["order_id"].nunique(),
 "Avg Rating": df["rating"].mean(),
 "Return Rate %": (df["order_status"]=="Returned").mean()*100,
 "Cancel Rate %": (df["order_status"]=="Cancelled").mean()*100,
}
print("\n=== KPIs ===")
for k,v in kpi.items(): print(f"{k:18}: {v:,.2f}")

# ---------- CHARTS ----------
def save(name): plt.tight_layout(); plt.savefig(f"charts/{name}.png", dpi=130); plt.close()

m = d.groupby("year_month")["revenue"].sum()
m.plot(figsize=(11,4), marker="o", title="Monthly Revenue Trend"); plt.ylabel("Revenue (₹)"); plt.xticks(rotation=60); save("01_monthly_revenue")

d.groupby("category")["revenue"].sum().sort_values().plot.barh(figsize=(8,4), title="Revenue by Category"); save("02_category_revenue")

d.groupby("product_name")["revenue"].sum().nlargest(10).sort_values().plot.barh(figsize=(8,5), title="Top 10 Products by Revenue"); save("03_top_products")

d.groupby("city")["revenue"].sum().sort_values().plot.barh(figsize=(8,4), title="Revenue by City"); save("04_city_revenue")

d.groupby("discount_band", observed=True).agg(units=("quantity","sum")).plot.bar(figsize=(7,4), title="Units Sold by Discount Band", legend=False); plt.xticks(rotation=0); save("05_discount_vs_units")

df["payment_method"].value_counts().plot.pie(autopct="%1.0f%%", figsize=(6,6), title="Payment Methods"); plt.ylabel(""); save("06_payment_mix")

pd.crosstab(d["weekday"], d["month_name"]).reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]).pipe(
    lambda x: sns.heatmap(x, cmap="YlOrRd")); plt.title("Orders: Weekday x Month"); save("07_heatmap")

ret = df.groupby("category")["order_status"].apply(lambda s:(s=="Returned").mean()*100).sort_values()
ret.plot.barh(figsize=(8,4), title="Return Rate % by Category", color="tomato"); save("08_return_rate")

# ---------- CUSTOMER RFM ----------
snap = d["order_date"].max() + pd.Timedelta(days=1)
rfm = d.groupby("customer_id").agg(recency=("order_date", lambda x:(snap-x.max()).days),
                                   frequency=("order_id","nunique"), monetary=("revenue","sum"))
rfm["R"]=pd.qcut(rfm["recency"],4,labels=[4,3,2,1]).astype(int)
rfm["F"]=pd.qcut(rfm["frequency"].rank(method="first"),4,labels=[1,2,3,4]).astype(int)
rfm["M"]=pd.qcut(rfm["monetary"],4,labels=[1,2,3,4]).astype(int)
rfm["score"]=rfm[["R","F","M"]].sum(axis=1)
rfm["segment"]=pd.cut(rfm["score"],[0,5,8,10,12],labels=["At Risk","Regular","Loyal","Champions"])
rfm.to_csv("data/customer_rfm.csv")
print("\n=== RFM segments ===\n", rfm["segment"].value_counts())

# ---------- LOAD TO SQL ----------
con = sqlite3.connect("data/amazon.db")
df.assign(order_date=df["order_date"].dt.strftime("%Y-%m-%d")).to_sql("sales", con, if_exists="replace", index=False)
print("\nSQLite DB created: data/amazon.db (table: sales)")
