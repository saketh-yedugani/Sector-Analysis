import yfinance as yf
import pandas as pd
import streamlit as st
import os

st.set_page_config(page_title="Sector Quarterly Performance", layout="wide")
st.title("📈 Sector Quarterly Performance Dashboard")

# Sector
sector_etfs = { 
    "Technology": "XLK", "Energy": "XLE", "Financials": "XLF",
    "Health Care": "XLV", "Consumer Discretionary": "XLY", "Consumer Staples": "XLP",
    "Industrials": "XLI", "Materials": "XLB", "Utilities": "XLU",
    "Real Estate": "XLRE", "Communication Services": "XLC"
}

# Quarters
quarters = {
    "Q1_2023": ("2023-01-01", "2023-03-31"), "Q2_2023": ("2023-04-01", "2023-06-30"),
    "Q3_2023": ("2023-07-01", "2023-09-30"), "Q4_2023": ("2023-10-01", "2023-12-31"),
    "Q1_2024": ("2024-01-01", "2024-03-31"), "Q2_2024": ("2024-04-01", "2024-06-30"),
    "Q3_2024": ("2024-07-01", "2024-09-30"), "Q4_2024": ("2024-10-01", "2024-12-31"),
    "Q1_2025": ("2025-01-01", "2025-03-31"), "Q2_2025": ("2025-04-01", "2025-06-30"),
    "Q3_2025": ("2025-07-01", "2025-09-30")
}

excel_filename = "sector_quarterly_performance_sorted.xlsx"

# nearest trading day Function
def nearest_trading_day(df, target, side="next"):
    target = pd.to_datetime(target)
    if target in df.index:
        return target
    if side == "next":
        future = df.index[df.index >= target]
        return future[0] if len(future) > 0 else df.index[-1]
    else:
        past = df.index[df.index <= target]
        return past[-1] if len(past) > 0 else df.index[0]


@st.cache_data
def compute_sector_returns():
    results = {}
    for sector, etf in sector_etfs.items():
        data = yf.download(etf, start="2023-01-01", end="2025-10-14", progress=False, auto_adjust=True)
        if data.empty:
            continue
        results[sector] = {}
        for q_name, (q_start, q_end) in quarters.items():
            start_day = nearest_trading_day(data, q_start, side="next")
            end_day = nearest_trading_day(data, q_end, side="prev")
            start_close = float(data['Close'].loc[start_day])
            end_close = float(data['Close'].loc[end_day])
            results[sector][q_name] = round((end_close - start_close) / start_close * 100, 2)
    df = pd.DataFrame(results).T
    df.index.name = "Sector"
    return df


if os.path.exists(excel_filename):
    df = pd.read_excel(excel_filename, index_col=0)
else:
    if st.button(" Run Analysis"):
        df = compute_sector_returns()
        df.to_excel(excel_filename, sheet_name="All Quarters")
    else:
        st.info("Click 'Run Analysis' to fetch ETF data and compute returns.")
        st.stop()  



st.subheader("Full Sector Performance Table")
st.dataframe(df.style.background_gradient(cmap="coolwarm", axis=1))

selected_quarter = st.selectbox("Select Quarter", df.columns)
st.subheader(f"Sector Performance for {selected_quarter}")
st.bar_chart(df[selected_quarter].sort_values(ascending=False))
