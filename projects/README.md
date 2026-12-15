# Sales Performance Analysis

Question: which products, regions and months bring the most sales?

Data: sample dataset of 1,015 orders for 2025, generated with `make_data.py` for practice (not real company data).

How to run:
```
pip install pandas numpy matplotlib
python make_data.py
python analysis.py
```

Steps: clean the data with pandas, run SQL queries (`queries.sql`) on it, and draw a dashboard image (`../../images/sales.png`).

Key results: total sales ₹154.4 lakh; Electronics is 69.2% of sales; South is the top region; best month is October.
