"""Creates a SAMPLE sales dataset for practice (not real company data).
It includes duplicates, missing regions and mixed date formats on purpose,
so the cleaning step in analysis.py has real work to do."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 1000

products = {
    "Laptop": ("Electronics", 52000), "Smartphone": ("Electronics", 18000),
    "Headphones": ("Electronics", 2500), "Office Chair": ("Furniture", 7500),
    "Study Desk": ("Furniture", 9000), "Bookshelf": ("Furniture", 5500),
    "Notebook Pack": ("Stationery", 250), "Pen Set": ("Stationery", 180),
    "Printer Paper": ("Stationery", 420), "Water Bottle": ("Home", 600),
    "Lamp": ("Home", 1400), "Mixer Grinder": ("Home", 3200),
}
names = list(products)
regions = ["South", "North", "East", "West"]

# more orders in the festive months (Oct, Nov) and fewer in Jan, Feb
days = pd.date_range("2025-01-01", "2025-12-31")
w = np.ones(len(days))
w[days.month.isin([10, 11])] = 1.8
w[days.month == 12] = 1.2
w[days.month.isin([1, 2])] = 0.8
order_dates = rng.choice(days, n, p=w / w.sum())

prod = rng.choice(names, n)
qty = np.where(pd.Series(prod).map(lambda p: products[p][0]).eq("Stationery"),
               rng.integers(2, 11, n), rng.integers(1, 4, n))

df = pd.DataFrame({
    "order_id": np.arange(1001, 1001 + n),
    "order_date": pd.to_datetime(order_dates).strftime("%Y-%m-%d"),
    "customer_id": rng.integers(100, 400, n),
    "product": prod,
    "category": [products[p][0] for p in prod],
    "region": rng.choice(regions, n, p=[0.35, 0.25, 0.15, 0.25]),
    "quantity": qty,
    "unit_price": [products[p][1] for p in prod],
    "discount": rng.choice([0, 0.05, 0.10, 0.15], n, p=[0.5, 0.2, 0.2, 0.1]),
})

# make the data messy on purpose
df.loc[rng.choice(n, 20, replace=False), "region"] = np.nan
bad = rng.choice(n, 25, replace=False)
df.loc[bad, "order_date"] = pd.to_datetime(df.loc[bad, "order_date"]).dt.strftime("%d/%m/%Y")
df = pd.concat([df, df.sample(15, random_state=1)], ignore_index=True)

df.to_csv("sales_data.csv", index=False)
print("rows written:", len(df))
