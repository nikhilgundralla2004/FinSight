from getpass import getpass

import mysql.connector
import numpy as np
import pandas as pd

conn = mysql.connector.connect(
    host="127.0.0.1", user="root",
    password=getpass("MySQL password: "), database="finsight"
)
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM stock_prices")
if cur.fetchone()[0] > 0:
    raise SystemExit("Prices already loaded.")

# Made-up starting prices for SAMPLE data
start = {
    "TCS": 3800, "INFY": 1600, "WIPRO": 280, "HCLTECH": 1700,
    "TECHM": 1500, "HDFCBANK": 900, "ICICIBANK": 1300, "SBIN": 800,
    "AXISBANK": 1150, "KOTAKBANK": 400, "RELIANCE": 1400, "ONGC": 250,
    "HINDUNILVR": 2400, "ITC": 420, "SUNPHARMA": 1750,
}

dates = pd.bdate_range("2026-01-01", "2026-12-24")  # weekdays only
rng = np.random.default_rng(42)  # same numbers on every run

cur.execute("SELECT company_id, symbol FROM companies")
rows = []
for company_id, symbol in cur.fetchall():
    price = start[symbol]
    for day in dates:
        price *= 1 + rng.normal(0.0003, 0.015)  # small daily change
        volume = int(rng.integers(500_000, 5_000_000))
        rows.append((company_id, day.date(), round(float(price), 2), volume))

cur.executemany(
    "INSERT INTO stock_prices (company_id, price_date, close_price, volume) "
    "VALUES (%s, %s, %s, %s)", rows
)

value = 25000
bench = []
for day in dates:
    value *= 1 + rng.normal(0.0003, 0.008)
    bench.append((day.date(), round(float(value), 2)))

cur.executemany(
    "INSERT INTO benchmark_prices (price_date, close_value) VALUES (%s, %s)", bench
)

conn.commit()
print(f"Loaded {len(rows)} stock prices and {len(bench)} benchmark values.")
conn.close()
