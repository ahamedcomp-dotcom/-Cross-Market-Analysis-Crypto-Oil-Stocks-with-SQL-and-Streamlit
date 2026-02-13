import streamlit as st
import sqlite3
import pandas as pd

# =========================================================
# Page Configuration
# =========================================================
st.set_page_config(page_title="Cross Market Analysis", layout="wide")

st.title("📊 Cross-Market Financial Analysis Dashboard")
st.markdown("Crypto | Oil | Stock Market Analysis using SQL")

# =========================================================
# Database Connection
# =========================================================
conn = sqlite3.connect("database.db")

# =========================================================
# Helper Function (Safe Value Display)
# =========================================================
def safe_metric_value(df):
    if df.empty:
        return "No Data"
    value = df.iloc[0, 0]
    if value is None:
        return "No Data"
    return round(value, 2)

# =========================================================
# Sidebar Navigation
# =========================================================
menu = st.sidebar.selectbox(
    "Navigation",
    ["Filters & Data Exploration",
     "SQL Query Runner",
     "Top 3 Crypto Analysis"]
)

# =========================================================
# 🔹 PAGE 1: Filters & Data Exploration
# =========================================================
if menu == "Filters & Data Exploration":

    st.header("📅 Market Overview with Date Filters")

    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")

    if start_date and end_date:

        # ------------------ AVERAGE CALCULATIONS ------------------

        btc_avg = pd.read_sql(f"""
            SELECT AVG(price_usd)
            FROM crypto_prices
            WHERE coin_id='bitcoin'
            AND date BETWEEN '{start_date}' AND '{end_date}'
        """, conn)

        oil_avg = pd.read_sql(f"""
            SELECT AVG(price_usd)
            FROM oil_prices
            WHERE date BETWEEN '{start_date}' AND '{end_date}'
        """, conn)

        sp_avg = pd.read_sql(f"""
            SELECT AVG(close)
            FROM stock_prices
            WHERE ticker='^GSPC'
            AND date BETWEEN '{start_date}' AND '{end_date}'
        """, conn)

        nifty_avg = pd.read_sql(f"""
            SELECT AVG(close)
            FROM stock_prices
            WHERE ticker='^NSEI'
            AND date BETWEEN '{start_date}' AND '{end_date}'
        """, conn)

        # ------------------ DISPLAY METRICS ------------------

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Bitcoin Avg Price", safe_metric_value(btc_avg))
        col2.metric("Oil Avg Price", safe_metric_value(oil_avg))
        col3.metric("S&P 500 Avg Close", safe_metric_value(sp_avg))
        col4.metric("NIFTY Avg Close", safe_metric_value(nifty_avg))

        # ------------------ DAILY SNAPSHOT (JOIN QUERY) ------------------

        st.subheader("📊 Daily Market Snapshot")

        snapshot = pd.read_sql(f"""
            SELECT c.date,
                   c.price_usd AS Bitcoin,
                   o.price_usd AS Oil,
                   s1.close AS SP500,
                   s2.close AS NIFTY
            FROM crypto_prices c
            JOIN oil_prices o ON c.date = o.date
            JOIN stock_prices s1 
                ON c.date = s1.date AND s1.ticker='^GSPC'
            JOIN stock_prices s2 
                ON c.date = s2.date AND s2.ticker='^NSEI'
            WHERE c.coin_id='bitcoin'
            AND c.date BETWEEN '{start_date}' AND '{end_date}'
            ORDER BY c.date DESC
        """, conn)

        if snapshot.empty:
            st.warning("No data available for selected date range.")
        else:
            st.dataframe(snapshot)

# =========================================================
# 🔹 PAGE 2: SQL Query Runner
# =========================================================
elif menu == "SQL Query Runner":

    st.header("🧪 SQL Query Runner")

    st.markdown("Run predefined analytical SQL queries directly inside Streamlit.")

    queries = {

    # =====================================================
    # 🟢 CRYPTOCURRENCIES TABLE
    # =====================================================

    "Top 3 Cryptocurrencies by Market Cap":
    """
    SELECT name, market_cap
    FROM cryptocurrencies
    ORDER BY market_cap DESC
    LIMIT 3;
    """,

    "Coins with Circulating Supply > 90%":
    """
    SELECT name, circulating_supply, total_supply
    FROM cryptocurrencies
    WHERE circulating_supply >= 0.9 * total_supply;
    """,

    "Coins Within 10% of ATH":
    """
    SELECT name, current_price, ath
    FROM cryptocurrencies
    WHERE current_price >= 0.9 * ath;
    """,

    "Average Market Cap Rank (Volume > $1B)":
    """
    SELECT AVG(market_cap_rank) AS avg_rank
    FROM cryptocurrencies
    WHERE total_volume > 1000000000;
    """,

    "Most Recently Updated Coin":
    """
    SELECT name, last_updated
    FROM cryptocurrencies
    ORDER BY last_updated DESC
    LIMIT 1;
    """,

    # =====================================================
    # 🟢 CRYPTO PRICES TABLE
    # =====================================================

    "Highest Bitcoin Price (Last 365 Days)":
    """
    SELECT MAX(price_usd) AS highest_price
    FROM crypto_prices
    WHERE coin_id='bitcoin'
    AND date >= DATE('now', '-365 day');
    """,

    "Average Ethereum Price (Past 1 Year)":
    """
    SELECT AVG(price_usd) AS avg_price
    FROM crypto_prices
    WHERE coin_id='ethereum'
    AND date >= DATE('now', '-365 day');
    """,

    "Bitcoin Price Trend — Jan 2025":
    """
    SELECT date, price_usd
    FROM crypto_prices
    WHERE coin_id='bitcoin'
    AND strftime('%Y-%m', date)='2025-01'
    ORDER BY date;
    """,

    "Coin with Highest Avg Price (1 Year)":
    """
    SELECT coin_id, AVG(price_usd) AS avg_price
    FROM crypto_prices
    WHERE date >= DATE('now', '-365 day')
    GROUP BY coin_id
    ORDER BY avg_price DESC
    LIMIT 1;
    """,

    "Bitcoin % Change (Sep 2024 vs Sep 2025)":
    """
    SELECT 
    (
        (SELECT AVG(price_usd)
         FROM crypto_prices
         WHERE coin_id='bitcoin'
         AND strftime('%Y-%m', date)='2025-09')
        -
        (SELECT AVG(price_usd)
         FROM crypto_prices
         WHERE coin_id='bitcoin'
         AND strftime('%Y-%m', date)='2024-09')
    )
    /
    (SELECT AVG(price_usd)
     FROM crypto_prices
     WHERE coin_id='bitcoin'
     AND strftime('%Y-%m', date)='2024-09')
    * 100 AS percentage_change;
    """,

    # =====================================================
    # 🟢 OIL PRICES TABLE
    # =====================================================

    "Highest Oil Price (Last 5 Years)":
    """
    SELECT MAX(price_usd) AS highest_price
    FROM oil_prices
    WHERE date >= DATE('now', '-5 year');
    """,

    "Average Oil Price Per Year":
    """
    SELECT strftime('%Y', date) AS year,
           AVG(price_usd) AS avg_price
    FROM oil_prices
    GROUP BY year
    ORDER BY year;
    """,

    "Oil Prices During COVID Crash":
    """
    SELECT date, price_usd
    FROM oil_prices
    WHERE date BETWEEN '2020-03-01' AND '2020-04-30'
    ORDER BY date;
    """,

    "Lowest Oil Price (Last 10 Years)":
    """
    SELECT MIN(price_usd) AS lowest_price
    FROM oil_prices
    WHERE date >= DATE('now', '-10 year');
    """,

    "Oil Volatility Per Year":
    """
    SELECT strftime('%Y', date) AS year,
           MAX(price_usd) - MIN(price_usd) AS volatility
    FROM oil_prices
    GROUP BY year
    ORDER BY year;
    """,

    # =====================================================
    # 🟢 STOCK PRICES TABLE
    # =====================================================

    "All Prices for S&P 500":
    """
    SELECT *
    FROM stock_prices
    WHERE ticker='^GSPC';
    """,

    "Highest NASDAQ Closing Price":
    """
    SELECT MAX(close) AS highest_close
    FROM stock_prices
    WHERE ticker='^IXIC';
    """,

    "Top 5 Highest Price Difference (S&P 500)":
    """
    SELECT date, high, low, (high - low) AS difference
    FROM stock_prices
    WHERE ticker='^GSPC'
    ORDER BY difference DESC
    LIMIT 5;
    """,

    "Monthly Avg Closing Price per Ticker":
    """
    SELECT ticker,
           strftime('%Y-%m', date) AS month,
           AVG(close) AS avg_close
    FROM stock_prices
    GROUP BY ticker, month
    ORDER BY ticker, month;
    """,

    "Average NSEI Volume in 2024":
    """
    SELECT AVG(volume) AS avg_volume
    FROM stock_prices
    WHERE ticker='^NSEI'
    AND strftime('%Y', date)='2024';
    """,

    # =====================================================
    # 🟣 JOIN QUERIES (CROSS MARKET)
    # =====================================================

    "Bitcoin vs Oil Average (2025)":
    """
    SELECT 
        AVG(c.price_usd) AS bitcoin_avg,
        AVG(o.price_usd) AS oil_avg
    FROM crypto_prices c
    JOIN oil_prices o ON c.date = o.date
    WHERE c.coin_id='bitcoin'
    AND strftime('%Y', c.date)='2025';
    """,

    "Bitcoin vs S&P 500 Daily":
    """
    SELECT c.date,
           c.price_usd AS bitcoin,
           s.close AS sp500
    FROM crypto_prices c
    JOIN stock_prices s ON c.date = s.date
    WHERE c.coin_id='bitcoin'
    AND s.ticker='^GSPC'
    ORDER BY c.date;
    """,

    "Ethereum vs NASDAQ (2025)":
    """
    SELECT c.date,
           c.price_usd AS ethereum,
           s.close AS nasdaq
    FROM crypto_prices c
    JOIN stock_prices s ON c.date = s.date
    WHERE c.coin_id='ethereum'
    AND s.ticker='^IXIC'
    AND strftime('%Y', c.date)='2025';
    """,

    "Oil Spike Days vs Bitcoin":
    """
    SELECT o.date,
           o.price_usd AS oil_price,
           c.price_usd AS bitcoin_price
    FROM oil_prices o
    JOIN crypto_prices c ON o.date = c.date
    WHERE c.coin_id='bitcoin'
    AND o.price_usd > (SELECT AVG(price_usd) FROM oil_prices)
    ORDER BY o.date;
    """,

    "Multi-Market Daily Comparison":
    """
    SELECT c.date,
           c.price_usd AS bitcoin,
           o.price_usd AS oil,
           s1.close AS sp500,
           s2.close AS nasdaq
    FROM crypto_prices c
    JOIN oil_prices o ON c.date = o.date
    JOIN stock_prices s1 ON c.date = s1.date AND s1.ticker='^GSPC'
    JOIN stock_prices s2 ON c.date = s2.date AND s2.ticker='^IXIC'
    WHERE c.coin_id='bitcoin'
    ORDER BY c.date;
    """
}

    selected_query = st.selectbox("Select Query", list(queries.keys()))

    if st.button("Run Query"):
        result = pd.read_sql(queries[selected_query], conn)
        if result.empty:
            st.warning("Query returned no results.")
        else:
            st.dataframe(result)

# =========================================================
# 🔹 PAGE 3: Top 3 Crypto Analysis
# =========================================================
elif menu == "Top 3 Crypto Analysis":

    st.header("💰 Top 3 Crypto Price Analysis")

    coin = st.selectbox(
        "Select Cryptocurrency",
        ["bitcoin", "ethereum", "tether"]
    )

    start_date = st.date_input("Start Date (Crypto)")
    end_date = st.date_input("End Date (Crypto)")

    if start_date and end_date:

        crypto_data = pd.read_sql(f"""
            SELECT date, price_usd
            FROM crypto_prices
            WHERE coin_id='{coin}'
            AND date BETWEEN '{start_date}' AND '{end_date}'
            ORDER BY date
        """, conn)

        if crypto_data.empty:
            st.warning("No data available for selected period.")
        else:
            st.subheader("📈 Daily Price Trend")
            st.line_chart(crypto_data.set_index("date"))

            st.subheader("📋 Daily Price Data")
            st.dataframe(crypto_data)

# =========================================================
# Close Connection
# =========================================================
conn.close()
