"""Sales Performance Analysis: clean with pandas, query with SQL, chart with matplotlib."""
import json
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# ---------- 1. Load and clean ----------
df = pd.read_csv("sales_data.csv")
rows_raw = len(df)

df = df.drop_duplicates()
dupes_removed = rows_raw - len(df)

missing_region = int(df["region"].isna().sum())
df["region"] = df["region"].fillna("Unknown")

slash = df["order_date"].str.contains("/")
df.loc[slash, "order_date"] = pd.to_datetime(df.loc[slash, "order_date"], format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d")
df["month"] = df["order_date"].dt.strftime("%Y-%m")
df["revenue"] = df["quantity"] * df["unit_price"] * (1 - df["discount"])

# ---------- 2. SQL queries ----------
queries = {
    "revenue_by_month": """SELECT month, ROUND(SUM(revenue)) AS revenue
FROM sales GROUP BY month ORDER BY month;""",
    "revenue_by_region": """SELECT region, ROUND(SUM(revenue)) AS revenue, COUNT(*) AS orders
FROM sales GROUP BY region ORDER BY revenue DESC;""",
    "revenue_by_category": """SELECT category, ROUND(SUM(revenue)) AS revenue
FROM sales GROUP BY category ORDER BY revenue DESC;""",
    "top_products": """SELECT product, ROUND(SUM(revenue)) AS revenue
FROM sales GROUP BY product ORDER BY revenue DESC LIMIT 5;""",
    "totals": """SELECT ROUND(SUM(revenue)) AS revenue, COUNT(*) AS orders,
ROUND(SUM(revenue) / COUNT(*)) AS avg_order_value FROM sales;""",
}
with open("queries.sql", "w") as f:
    for name, q in queries.items():
        f.write(f"-- {name}\n{q}\n\n")

con = sqlite3.connect(":memory:")
df.assign(order_date=df["order_date"].dt.strftime("%Y-%m-%d")).to_sql("sales", con, index=False)
res = {name: pd.read_sql(q, con) for name, q in queries.items()}

# ---------- 3. Findings ----------
m, r, c, p, t = (res[k] for k in ["revenue_by_month", "revenue_by_region", "revenue_by_category", "top_products", "totals"])
total = float(t["revenue"][0])
best_m = m.loc[m["revenue"].idxmax()]
worst_m = m.loc[m["revenue"].idxmin()]
findings = {
    "rows_raw": rows_raw, "duplicates_removed": dupes_removed, "missing_region_filled": missing_region,
    "rows_clean": len(df), "total_revenue": total, "orders": int(t["orders"][0]),
    "avg_order_value": float(t["avg_order_value"][0]),
    "top_region": r.iloc[0]["region"], "top_region_share": round(float(r.iloc[0]["revenue"]) / total * 100, 1),
    "top_category": c.iloc[0]["category"], "top_category_share": round(float(c.iloc[0]["revenue"]) / total * 100, 1),
    "top_product": p.iloc[0]["product"], "top_product_share": round(float(p.iloc[0]["revenue"]) / total * 100, 1),
    "best_month": best_m["month"], "best_month_revenue": float(best_m["revenue"]),
    "worst_month": worst_m["month"], "worst_month_revenue": float(worst_m["revenue"]),
}
json.dump(findings, open("findings.json", "w"), indent=2)

# ---------- 4. Dashboard image ----------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(2, 2, figsize=(11, 7), dpi=130)
fig.suptitle("Sales Performance 2025 (sample dataset)", fontsize=14, fontweight="bold", x=0.02, ha="left")
blue, dark = "#2447d6", "#0e1b33"

ax[0, 0].plot(m["month"].str[5:], m["revenue"] / 1e5, color=blue, marker="o", linewidth=2)
ax[0, 0].set_title("Revenue by month (₹ lakh)", loc="left", fontweight="bold")

ax[0, 1].bar(r["region"], r["revenue"] / 1e5, color=blue)
ax[0, 1].set_title("Revenue by region (₹ lakh)", loc="left", fontweight="bold")

ax[1, 0].barh(c["category"][::-1], c["revenue"][::-1] / 1e5, color=dark)
ax[1, 0].set_title("Revenue by category (₹ lakh)", loc="left", fontweight="bold")

ax[1, 1].barh(p["product"][::-1], p["revenue"][::-1] / 1e5, color=blue)
ax[1, 1].set_title("Top 5 products (₹ lakh)", loc="left", fontweight="bold")

fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig("../../images/sales.png")

print(json.dumps(findings, indent=2))
