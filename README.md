# Retail Profitability Analysis — Sample Superstore

High sales volume, thin profit. This project finds where the money actually leaks, and which discount policy is causing it.

**Tools:** SQL (SQLite) · Python (pandas, matplotlib) · Excel (initial cleaning)

---

## Business problem

The company posts strong revenue but the profit line does not follow it. The board question is blunt: **which categories and sub-categories drag profitability down despite high sales, and which discount strategy is quietly destroying margin?**

## Business questions

Eight, all answered in [`sql/business_questions.sql`](sql/business_questions.sql):

1. Revenue and profit margin per category
2. Sub-categories with negative profit
3. Monthly sales and profit trend
4. Revenue and profit per customer segment
5. Top 10 most profitable customers
6. Impact of discount level on profit
7. Performance per region
8. Average shipping days per ship mode

## Data source and limitations

**Sample Superstore Dataset** — a public retail dataset widely used for analytics practice. 9,994 valid transactions, January 2014 to December 2017, retail sales in the United States.

**Limitation:** the data is synthetic. Absolute figures describe no real company, but the method — bucketing a continuous variable and comparing margin across buckets — is the standard retail approach.

## Data cleaning

Full process in [`analysis/01_data_cleaning.py`](analysis/01_data_cleaning.py).

| Issue found | Decision | Reason |
|---|---|---|
| File encoded cp1252, not UTF-8 | Read with the correct encoding | Accented customer and product names break a UTF-8 read |
| 16 cells with stray whitespace in product names | Trimmed | Whitespace would split one product into two groups during aggregation |
| Dates stored as MM/DD/YYYY strings | Converted to datetime | Required for monthly and yearly aggregation |
| No shipping duration column | Added `Shipping Days` | Operational analysis needs it |
| No profit margin column | Added `Profit Margin` | Derived metric for comparing categories of different size |

Validated before analysis: **0 missing values**, **0 duplicate rows**, **0 non-positive sales or quantities**, **0 discounts outside 0–1**, and **0 shipments dated before their order**. The source is clean, so no rows were dropped — the work here is validation and feature engineering, not repair.

## Key findings

### 1. Furniture has a margin seven times lower than its peers
| Category | Total sales | Profit margin |
|---|---|---|
| Technology | $836,154 | **17.4%** |
| Office Supplies | $719,047 | **17.0%** |
| Furniture | $741,999 | **2.5%** |

Furniture generates nearly the same revenue as Technology and returns almost none of the profit.

![Profit margin per category](analysis/charts/01_profit_margin_by_category.png)

### 2. Three sub-categories lose money outright
**Tables** (−$17,725), **Bookcases** (−$3,473), and **Supplies** (−$1,189). Two of the three sit inside Furniture, confirming finding 1 rather than contradicting it.

![Sub-categories with negative profit](analysis/charts/02_negative_profit_subcategories.png)

### 3. Discount above 20% flips average profit negative
This is the most actionable result in the project.

| Discount band | Transactions | Average profit per order |
|---|---|---|
| 0% | 4,798 | **+$66.90** |
| 1–20% | 3,803 | **+$26.50** |
| 21–40% | 460 | **−$77.86** |
| 41%+ | 933 | **−$106.71** |

There is a clear cliff between 20% and 21%. Below it, every order is profitable on average. Above it, every order loses money on average — and 1,393 orders sit above that line.

![Discount impact on profit](analysis/charts/03_discount_impact_on_profit.png)

### 4. Sales are strongly seasonal
Revenue climbs consistently into November and December, indicating holiday-driven purchasing. This holds across all four years in the data.

![Monthly sales trend](analysis/charts/04_monthly_sales_trend.png)

### 5. Central region has the weakest margin
| Region | Sales | Margin |
|---|---|---|
| West | $725,458 | 14.9% |
| East | $678,781 | 13.5% |
| South | $391,722 | 11.9% |
| Central | $501,240 | **7.9%** |

Central sells more than South but earns proportionally less — pointing at cost structure or discounting behaviour rather than demand.

## Recommendations

1. **Reprice or exit Tables and Bookcases.** Together they lose $21,198 on $321,846 of sales. Volume is not the problem; the unit economics are.
2. **Cap discounts at 20%.** Above that line the average order loses money at every level. Exceptions need a written reason (clearance, contract terms), not a sales target.
3. **Investigate Central region's cost structure.** A 7.9% margin against West's 14.9% on comparable volume is an operational gap, not a pricing one.
4. **Plan inventory around Q4.** Four years of consistent November–December peaks justify building stock ahead of the season rather than reacting to it.

## Repository structure

```
superstore-profitability-analysis/
├── data/
│   ├── superstore.csv           # raw
│   └── superstore_clean.csv     # after cleaning
├── sql/
│   └── business_questions.sql   # 8 business queries
├── analysis/
│   ├── 01_data_cleaning.py
│   ├── 02_visualizations.py
│   └── charts/
├── superstore.db                # SQLite database (clean data loaded)
└── README.md
```

## Running it

```bash
pip install pandas matplotlib
cd analysis
python 01_data_cleaning.py
python -c "import pandas as pd, sqlite3; pd.read_csv('../data/superstore_clean.csv').to_sql('orders', sqlite3.connect('../superstore.db'), if_exists='replace', index=False)"
python 02_visualizations.py
```

Then open `superstore.db` in any SQLite client and run `sql/business_questions.sql`.

## Author

[Farshal](https://github.com/Farshal) — data analytics and policy research.
