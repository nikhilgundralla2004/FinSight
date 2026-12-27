from getpass import getpass

import mysql.connector

conn = mysql.connector.connect(
    host="127.0.0.1", user="root",
    password=getpass("MySQL password: "), database="finsight"
)
cur = conn.cursor()

# Parent tables first
tables = ["companies", "investors", "portfolios", "stock_prices",
          "benchmark_prices", "holdings", "transactions"]

with open("schema.sql", "w", encoding="utf-8") as f:
    f.write("CREATE DATABASE IF NOT EXISTS finsight;\nUSE finsight;\n\n")
    for table in tables:
        cur.execute(f"SHOW CREATE TABLE {table}")
        f.write(cur.fetchone()[1] + ";\n\n")


def sql_value(v):
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)


# Prices are not exported: load_prices.py creates them
with open("data.sql", "w", encoding="utf-8") as f:
    f.write("USE finsight;\n\n")
    for table in ["companies", "investors", "portfolios",
                  "transactions", "holdings"]:
        cur.execute(f"SELECT * FROM {table}")
        columns = ", ".join(cur.column_names)
        for row in cur.fetchall():
            values = ", ".join(
                sql_value(v if isinstance(v, (int, str)) else str(v))
                for v in row
            )
            f.write(f"INSERT INTO {table} ({columns}) VALUES ({values});\n")

conn.close()
print("Created schema.sql and data.sql")