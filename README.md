# Amazon Sales & Product Analysis
**Tools:** Python (pandas, matplotlib, seaborn) | SQL (SQLite) | Power BI

## 1. Objective
Analyse Amazon-style e-commerce sales to find top categories/products, seasonality, discount impact,
return behaviour, regional demand and customer segments, and present them in an interactive Power BI dashboard.

## 2. Dataset
`data/amazon_sales_raw.csv` – 8,040 rows (40 duplicates + 120 missing ratings injected on purpose for cleaning).
Columns: order_id, order_date, product_id, product_name, category, brand, list_price, discount_pct, quantity,
rating, customer_id, city, state, payment_method, order_status.
> Using a real Kaggle dataset? Rename its columns to match the above and put it in `data/amazon_sales_raw.csv`.

## 3. Project Structure
```
generate_data.py      -> creates raw dataset
analysis.py           -> cleaning, feature engineering, KPIs, charts, RFM, loads SQLite DB
sql/queries.sql       -> 12 business queries (joins-free, CTE, window functions)
data/amazon_sales_clean.csv  -> import into Power BI
data/customer_rfm.csv        -> customer segments (import into Power BI)
data/amazon.db        -> SQLite database (table: sales)
charts/               -> 8 PNG charts
```
Run: `pip install pandas numpy matplotlib seaborn` then `python generate_data.py && python analysis.py`

## 4. Python Work
- Removed duplicates, imputed missing ratings with category median
- Features: selling_price, revenue, year/month, weekday, discount_band
- KPIs on Delivered orders only; RFM segmentation (Champions / Loyal / Regular / At Risk)

## 5. Key Results (from this dataset)
| KPI | Value |
|---|---|
| Total Revenue | ₹1.25 Cr |
| Orders | 7,016 |
| Units Sold | 10,865 |
| Avg Order Value | ₹1,781 |
| Avg Rating | 4.08 |
| Return / Cancel Rate | 7.55% / 4.75% |

- Home & Kitchen (30.8%) and Electronics (24.9%) generate over 55% of revenue.
- Festive quarter (Oct–Dec) shows higher monthly revenue (see SQL query 12).
- ~19% of customers (Champions) can be targeted for loyalty offers; 583 "At Risk" customers for win-back campaigns.

## 6. Power BI Dashboard – Step by Step
1. **Get Data → Text/CSV** → load `amazon_sales_clean.csv` and `customer_rfm.csv`. Transform: set `order_date` as Date.
2. **Date table** (Modeling → New Table):
```DAX
DateTable = ADDCOLUMNS(CALENDAR(DATE(2024,1,1),DATE(2025,12,31)),"Year",YEAR([Date]),"MonthNo",MONTH([Date]),"Month",FORMAT([Date],"MMM"))
```
Relate `DateTable[Date]` → `amazon_sales_clean[order_date]`; relate `customer_rfm[customer_id]` → sales `customer_id`.
3. **Measures:**
```DAX
Total Revenue = CALCULATE(SUM(amazon_sales_clean[revenue]), amazon_sales_clean[order_status]="Delivered")
Total Orders  = CALCULATE(DISTINCTCOUNT(amazon_sales_clean[order_id]), amazon_sales_clean[order_status]="Delivered")
Units Sold    = CALCULATE(SUM(amazon_sales_clean[quantity]), amazon_sales_clean[order_status]="Delivered")
AOV           = DIVIDE([Total Revenue],[Total Orders])
Avg Rating    = AVERAGE(amazon_sales_clean[rating])
Return Rate % = DIVIDE(CALCULATE(COUNTROWS(amazon_sales_clean),amazon_sales_clean[order_status]="Returned"),COUNTROWS(amazon_sales_clean))
Revenue LY    = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))
YoY Growth %  = DIVIDE([Total Revenue]-[Revenue LY],[Revenue LY])
```
4. **Page 1 – Executive Overview:** 5 KPI cards (Revenue, Orders, AOV, Avg Rating, Return Rate) · Line chart (Revenue by Month) · Donut (Revenue by Category) · Bar (Top 10 Products) · Slicers: Year, Category, City.
5. **Page 2 – Customer & Region:** Filled map (State → Revenue) · Bar (City) · Donut (Payment Method) · Stacked bar (RFM Segment count) · Table (Top customers).
6. **Page 3 – Pricing & Returns:** Column (Units by discount_band) · Scatter (selling_price vs rating, size = quantity) · Bar (Return Rate by Category) · Matrix (Category × Month revenue, conditional formatting).
7. Theme: dark blue/orange (Amazon style), add title banner, bookmarks and page navigation buttons. Publish to Power BI Service and take screenshots for portfolio.

## 7. Recommendations
1. Stock up and run ads on Home & Kitchen and Electronics before Oct–Dec.
2. Keep discounts at 10–20%; deeper discounts need margin checks.
3. Investigate categories with high return rate (quality / description issues).
4. Promote UPI-friendly checkout and reduce COD to cut cancellations.
5. Launch win-back campaign for At-Risk customers.

## 8. Resume Line
*Analysed 8,000+ Amazon orders using Python and SQL (window functions, CTEs) and built a 3-page interactive Power BI dashboard with DAX KPIs, RFM customer segmentation and YoY analysis; identified top categories driving 55% of revenue and festive-season demand patterns.*
