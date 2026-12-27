# FinSight: Financial Data & Portfolio Analytics

A web app that analyses company, sector and portfolio performance using MySQL, SQL and Streamlit.

> **Note:** Prices, volumes, investors and transactions are simulated sample data.

## Features
- **Dashboard:** totals, top 5 companies, sector performance, portfolio summary
- **Company analysis:** latest, average, highest and lowest price, daily return, charts
- **Sector analysis:** company count, average return, volume, sector comparison
- **Portfolio analysis:** investment value, profit/loss, allocation, sector exposure

## Tech Stack
Python, Streamlit, MySQL, Pandas, Plotly, Git

## Architecture
MySQL → SQL queries → Python and Pandas → Streamlit and Plotly

## Database
Tables: `companies`, `stock_prices`, `benchmark_prices`, `investors`, `portfolios`, `holdings`, `transactions`

## SQL Concepts Used
JOIN, GROUP BY, HAVING, CASE, subqueries, CTEs, window functions (LAG, RANK), parameterized queries

## Future Improvements
- Use real historical market data
- Compare portfolios with the benchmark
- Add tests and faster queries for large data

## How to Run
Requires Python, MySQL 8 and a local `root` user.

1. Clone the repository:
   `git clone https://github.com/nikhilgundralla2004/FinSight.git`
2. In MySQL Workbench, run `schema.sql`, then `data.sql`.
3. In the project folder, create and activate a virtual environment (Windows):
   `python -m venv venv`
   `venv\Scripts\activate`
4. Install the libraries: `pip install -r requirements.txt`
5. Generate the sample prices: `python load_prices.py`
6. Start the app: `streamlit run app.py`
## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Company Analysis
![Company analysis](screenshots/company.png)

### Sector Analysis
![Sector analysis](screenshots/sector.png)

### Portfolio Analysis
![Portfolio analysis](screenshots/portfolio.png)