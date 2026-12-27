import mysql.connector
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="FinSight", layout="wide")
st.title("FinSight")
st.caption("Financial Data & Portfolio Analytics (sample data)")

password = st.sidebar.text_input("MySQL password", type="password")
if not password:
    st.info("Enter your MySQL password in the sidebar.")
    st.stop()


def run_query(sql, params=None):
    conn = mysql.connector.connect(
        host="127.0.0.1", user="root", password=password, database="finsight"
    )
    cur = conn.cursor()
    cur.execute(sql, params)
    df = pd.DataFrame.from_records(
        cur.fetchall(), columns=cur.column_names, coerce_float=True
    )
    conn.close()
    return df


try:
    run_query("SELECT 1")
except mysql.connector.Error as e:
    st.error(f"Database error: {e}")
    st.stop()

RETURNS_SQL = """
WITH edges AS (
  SELECT company_id, MIN(price_date) AS first_date, MAX(price_date) AS last_date,
         AVG(volume) AS avg_volume
  FROM stock_prices GROUP BY company_id
)
SELECT c.symbol, c.sector, e.avg_volume,
  ROUND((l.close_price - f.close_price) / f.close_price * 100, 2) AS return_pct
FROM edges e
JOIN companies c ON c.company_id = e.company_id
JOIN stock_prices f ON f.company_id = e.company_id AND f.price_date = e.first_date
JOIN stock_prices l ON l.company_id = e.company_id AND l.price_date = e.last_date
ORDER BY return_pct DESC
"""

HOLDINGS_SQL = """
SELECT p.name AS portfolio, c.symbol, c.sector, h.quantity, h.avg_buy_price,
  s.close_price AS latest_price,
  h.quantity * h.avg_buy_price AS invested,
  h.quantity * s.close_price AS current_value,
  h.quantity * (s.close_price - h.avg_buy_price) AS profit_loss
FROM holdings h
JOIN portfolios p ON p.portfolio_id = h.portfolio_id
JOIN companies c ON c.company_id = h.company_id
JOIN stock_prices s ON s.company_id = h.company_id
  AND s.price_date = (SELECT MAX(price_date) FROM stock_prices)
"""

page = st.sidebar.radio(
    "Page", ["Dashboard", "Company", "Sector", "Portfolio"]
)

if page == "Dashboard":
    counts = run_query("""
        SELECT (SELECT COUNT(*) FROM companies) AS companies,
               (SELECT COUNT(*) FROM portfolios) AS portfolios,
               (SELECT COUNT(*) FROM transactions) AS transactions
    """)
    a, b, c = st.columns(3)
    a.metric("Companies", int(counts["companies"][0]))
    b.metric("Portfolios", int(counts["portfolios"][0]))
    c.metric("Transactions", int(counts["transactions"][0]))

    returns = run_query(RETURNS_SQL)
    left, right = st.columns(2)
    left.subheader("Top 5 companies")
    left.plotly_chart(px.bar(returns.head(5), x="symbol", y="return_pct"))
    sectors = returns.groupby("sector", as_index=False)["return_pct"].mean()
    right.subheader("Sector performance (average %)")
    right.plotly_chart(px.bar(sectors, x="sector", y="return_pct"))

    st.subheader("Portfolio summary")
    data = run_query(HOLDINGS_SQL)
    summary = data.groupby("portfolio", as_index=False)[
        ["invested", "current_value", "profit_loss"]
    ].sum()
    st.dataframe(summary, hide_index=True)

elif page == "Company":
    companies = run_query("SELECT company_id, name FROM companies ORDER BY name")
    name = st.selectbox("Company", companies["name"])
    company_id = int(companies.loc[companies["name"] == name, "company_id"].iloc[0])

    prices = run_query("""
        SELECT price_date, close_price, volume,
          ROUND((close_price - LAG(close_price) OVER w)
                / LAG(close_price) OVER w * 100, 2) AS daily_return_pct
        FROM stock_prices
        WHERE company_id = %s
        WINDOW w AS (ORDER BY price_date)
        ORDER BY price_date
    """, (company_id,))
    latest = prices.iloc[-1]

    a, b, c = st.columns(3)
    a.metric("Latest price", f"₹{latest['close_price']:,.2f}")
    b.metric("Daily return", f"{latest['daily_return_pct']:.2f}%")
    c.metric("Average price", f"₹{prices['close_price'].mean():,.2f}")
    d, e, f = st.columns(3)
    d.metric("Highest price", f"₹{prices['close_price'].max():,.2f}")
    e.metric("Lowest price", f"₹{prices['close_price'].min():,.2f}")
    f.metric("Average volume", f"{prices['volume'].mean():,.0f}")

    st.plotly_chart(px.line(prices, x="price_date", y="close_price", title="Price"))
    st.plotly_chart(px.bar(prices, x="price_date", y="volume", title="Volume"))
    st.subheader("Historical prices")
    st.dataframe(prices.sort_values("price_date", ascending=False), hide_index=True)

elif page == "Sector":
    returns = run_query(RETURNS_SQL)
    sector = st.selectbox("Sector", sorted(returns["sector"].unique()))
    chosen = returns[returns["sector"] == sector]

    a, b, c = st.columns(3)
    a.metric("Companies", len(chosen))
    b.metric("Average return", f"{chosen['return_pct'].mean():.2f}%")
    c.metric("Average daily volume", f"{chosen['avg_volume'].sum():,.0f}")

    st.subheader("Top 5 companies")
    st.dataframe(chosen.head(5), hide_index=True)
    st.subheader("Sector comparison")
    sectors = returns.groupby("sector", as_index=False)["return_pct"].mean()
    st.plotly_chart(px.bar(sectors, x="sector", y="return_pct"))

else:
    data = run_query(HOLDINGS_SQL)
    portfolio = st.selectbox("Portfolio", sorted(data["portfolio"].unique()))
    chosen = data[data["portfolio"] == portfolio]
    invested = chosen["invested"].sum()
    current = chosen["current_value"].sum()
    profit = current - invested

    a, b, c, d = st.columns(4)
    a.metric("Invested", f"₹{invested:,.2f}")
    b.metric("Current value", f"₹{current:,.2f}")
    c.metric("Profit / Loss", f"₹{profit:,.2f}")
    d.metric("Return", f"{profit / invested * 100:.2f}%")

    left, right = st.columns(2)
    left.plotly_chart(px.pie(chosen, names="symbol", values="current_value",
                             title="Allocation"))
    right.plotly_chart(px.pie(chosen, names="sector", values="current_value",
                              title="Sector exposure"))
    st.subheader("Holdings")
    st.dataframe(chosen.drop(columns="portfolio"), hide_index=True)