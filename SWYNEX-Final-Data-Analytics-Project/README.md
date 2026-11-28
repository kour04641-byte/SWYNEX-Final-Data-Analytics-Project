# Cafe Sales: End-to-End Data Analytics Case Study

**SWYNEX Data Analytics and AI Internship, Task 4.** A complete case study that takes a messy raw dataset through cleaning, exploratory analysis and an interactive dashboard, and ends with business recommendations.

| Stage | Earlier task repo |
|---|---|
| Data cleaning | [SWYNEX-Data-Cleaning-Preparation](https://github.com/kour04641-byte/SWYNEX-Data-Cleaning-Preparation) |
| Exploratory analysis | [SWYNEX-Exploratory-Data-Analysis](https://github.com/kour04641-byte/SWYNEX-Exploratory-Data-Analysis) |
| Dashboard | [SWYNEX-Interactive-Dashboard](https://github.com/kour04641-byte/SWYNEX-Interactive-Dashboard) |

**Live dashboard:** [https://kour04641-byte.github.io/SWYNEX-Final-Data-Analytics-Project/dashboard/](https://kour04641-byte.github.io/SWYNEX-Final-Data-Analytics-Project/dashboard/)

## Results at a glance
| Revenue | Orders | Avg order value | Top item | Data repaired |
|---|---|---|---|---|
| **$89,096** | **9,977** | **$8.93** | **Salad (21.4% of revenue)** | **~1,950 missing values recovered exactly** |

## 1. Problem statement
A cafe records every sale but its data is messy and nobody has analysed it. The owner wants to know:
1. Which menu items actually drive revenue?
2. Does demand change by month or weekday?
3. How do in-store and takeaway sales, and the payment methods, compare?
4. Are there unusual transactions?
5. Is the data reliable enough to make decisions from?

## 2. Dataset
- **Source:** [Cafe Sales - Dirty Data for Cleaning Training](https://www.kaggle.com/datasets/ahmedmohamed2003/cafe-sales-dirty-data-for-cleaning-training) (Kaggle). It is **synthetic practice data**, not real customer records.
- **Size:** 10,000 transactions, 8 columns: `Transaction ID, Item, Quantity, Price Per Unit, Total Spent, Payment Method, Location, Transaction Date` (all of 2023).
- **Business meaning:** revenue here is sales value, not profit, because there is no cost data.

## 3. Data cleaning
Script: `src/clean_data.py` and `src/cafe_rules.py`. Full report: `data/cleaned/cleaning_report.md`.

| Issue found | Count | What I did |
|---|---|---|
| Missing values (blank, `ERROR`, `UNKNOWN`) | 10,082 cells | Converted to real nulls |
| Wrong data types | 4 columns | Converted to numeric and date |
| Duplicate rows / duplicate IDs | 0 | Checked, none removed |
| Spelling or case variants | 0 | Checked, none found |

**Repairs from the data's own rules.** Each item always has the same price, and `total = quantity x price` held on all 8,544 complete rows with zero exceptions. Using that I recovered about 1,950 values exactly (479 prices from item, 479 totals, 456 quantities, 48 prices from totals, 489 items from unique prices). Rows with quantity, price and total all present rose from **8,544 to 9,974**.

**Deliberate choices.** I did not fill missing dates or amounts with averages, since that would invent revenue. Text gaps became `Unknown`, and one mostly empty row was dropped (10,000 to 9,999 rows).

## 4. Analysis
Script: `src/eda.py`. Charts: `outputs/charts/`. Statistics: `outputs/summary_statistics.csv`.

![items](outputs/charts/1_items_orders_vs_revenue.png)

1. **Price drives revenue, not popularity.** Coffee has the most orders (1,286) but 8.8% of revenue. Salad has about the same orders (1,270) and 21.4% of revenue.
2. **Three items carry half the revenue.** Salad, Sandwich and Smoothie bring 51.8%. Coffee, Tea and Cookie are 39% of orders but 18.9% of revenue.
3. **No seasonality.** Average daily revenue stays between $222 (July) and $245 (June) across months, and between $225 (Wednesday) and $238 (Thursday) across weekdays.

![monthly](outputs/charts/2_monthly_daily_revenue.png)

4. **Channels are balanced.** In-store 50.6% and takeaway 49.4% of known-location revenue. Cash, credit card and digital wallet are about one third each.

![channels](outputs/charts/4_location_and_payment.png)

5. **No anomalies.** Order values run from $1 to $25 with 0 outliers within items. Quantity and price influence order value about equally (correlations 0.70 and 0.65).

## 5. Dashboard
**[Open the live interactive dashboard](https://kour04641-byte.github.io/SWYNEX-Final-Data-Analytics-Project/dashboard/)** | [Task 3 dashboard repo](https://github.com/kour04641-byte/SWYNEX-Interactive-Dashboard)

Folder: `dashboard/`. Open `dashboard/index.html` in any browser. It is a custom web dashboard (HTML, CSS, JavaScript, hand-drawn SVG charts), not Power BI or Tableau.

[![dashboard](dashboard/dashboard.png)](https://kour04641-byte.github.io/SWYNEX-Final-Data-Analytics-Project/dashboard/)

- 5 KPI cards, 6 charts and a key-findings panel
- Filters for date range, location, payment method and item
- Click a bar in the item, location or payment chart to filter everything; Reset and Download CSV buttons

## 6. Key business insights and recommendations
| Insight | Recommendation |
|---|---|
| Salad, Sandwich and Smoothie bring 51.8% of revenue | Give them the best menu placement and promotion |
| Low-priced items (Coffee, Tea, Cookie) are 39% of orders but 19% of revenue | Bundle them with higher-priced items to lift the average order value. Illustration: each extra $1 per order is about $9,977 a year at this volume |
| Sales are flat across months and weekdays | There is no data-based case for seasonal staffing changes; test promotions to create demand instead |
| Both channels and all payment methods are balanced | Keep supporting all of them; none can be dropped without losing about a third to a half of sales |
| 39.6% of locations and 31.8% of payment methods are unknown | Record both at checkout, so channel decisions rest on complete data |

## 7. Limitations and next steps
- Synthetic data, one year only, so real-world patterns (seasons, rush hours) are weaker than they would be in a real cafe.
- Revenue only: adding product costs would allow profit and margin analysis.
- No customer IDs, so repeat-customer analysis is not possible.
- Next: add cost and customer data, build a forecast, and recreate the dashboard in Power BI or Tableau.

## 8. Skills demonstrated
Data cleaning and validation (pandas), exploratory analysis, data visualisation, dashboard design, business storytelling, reproducible project structure and documentation.

## 9. Project structure and how to run
```
data/raw/                 original dirty dataset
data/cleaned/             cleaned dataset and cleaning report
src/                      cleaning, analysis and dashboard-data scripts
outputs/                  charts and summary statistics
dashboard/                interactive dashboard (open index.html)
run_all.py                runs the whole pipeline
```
```bash
pip install -r requirements.txt
python run_all.py
```
