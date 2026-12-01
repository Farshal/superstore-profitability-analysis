"""
Key insight visualisations - Sample Superstore
"""
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

conn = sqlite3.connect("../superstore.db")
plt.rcParams["figure.facecolor"] = "white"

# --- Chart 1: Profit margin per category (highlights the weak Furniture margin) ---
df1 = pd.read_sql("""
    SELECT Category, ROUND(SUM(Profit)*100.0/SUM(Sales),2) AS margin
    FROM orders GROUP BY Category ORDER BY margin
""", conn)
fig, ax = plt.subplots(figsize=(7, 4))
colors = ["#d62728" if m < 10 else "#2ca02c" for m in df1["margin"]]
ax.barh(df1["Category"], df1["margin"], color=colors)
ax.set_xlabel("Profit Margin (%)")
ax.set_title("Profit Margin per Category\n(Furniture far behind)")
for i, v in enumerate(df1["margin"]):
    ax.text(v + 0.3, i, f"{v}%", va="center")
plt.tight_layout()
plt.savefig("charts/01_profit_margin_by_category.png", dpi=120)
plt.close()

# --- Chart 2: Sub-categories with negative profit ---
df2 = pd.read_sql("""
    SELECT "Sub-Category" AS sub, SUM(Profit) AS profit
    FROM orders GROUP BY sub HAVING profit < 0 ORDER BY profit
""", conn)
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(df2["sub"], df2["profit"], color="#d62728")
ax.set_xlabel("Total Profit (USD)")
ax.set_title("Sub-Categories with NEGATIVE Profit")
plt.tight_layout()
plt.savefig("charts/02_negative_profit_subcategories.png", dpi=120)
plt.close()

# --- Chart 3: Discount impact on average profit ---
df3 = pd.read_sql("""
    SELECT
        CASE WHEN Discount=0 THEN '0%'
             WHEN Discount<=0.2 THEN '1-20%'
             WHEN Discount<=0.4 THEN '21-40%'
             ELSE '41%+' END AS bracket,
        AVG(Profit) AS avg_profit
    FROM orders GROUP BY bracket
""", conn)
order = ["0%", "1-20%", "21-40%", "41%+"]
df3["bracket"] = pd.Categorical(df3["bracket"], categories=order, ordered=True)
df3 = df3.sort_values("bracket")
fig, ax = plt.subplots(figsize=(7, 4))
colors = ["#2ca02c" if v > 0 else "#d62728" for v in df3["avg_profit"]]
ax.bar(df3["bracket"].astype(str), df3["avg_profit"], color=colors)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_ylabel("Average Profit per Order (USD)")
ax.set_title("Discount Above 20% Turns Average Profit NEGATIVE")
plt.tight_layout()
plt.savefig("charts/03_discount_impact_on_profit.png", dpi=120)
plt.close()

# --- Chart 4: Monthly sales trend ---
df4 = pd.read_sql("""
    SELECT "Order Month" AS month, SUM(Sales) AS sales
    FROM orders GROUP BY month ORDER BY month
""", conn)
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(df4["month"], df4["sales"], marker="o", markersize=3, color="#1f77b4")
ax.set_title("Monthly Sales Trend (2014-2017)")
ax.set_ylabel("Total Sales (USD)")
ax.set_xticks(df4["month"][::4])
ax.set_xticklabels(df4["month"][::4], rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/04_monthly_sales_trend.png", dpi=120)
plt.close()

conn.close()
print("4 charts saved to analysis/charts/")
