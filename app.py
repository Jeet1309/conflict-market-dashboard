import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
# from streamlit_autorefresh import st_autorefresh

# st_autorefresh(interval=60000)

st.set_page_config(layout="wide")

st.title("🌍 Global Conflict Market Dashboard")

assets = {
    "Gold": "GC=F",
    "Crude Oil": "CL=F",
    "Nifty 50": "^NSEI",
    "S&P 500": "^GSPC",
    "VIX": "^VIX"
}

data = {}

# Download data
for name, ticker in assets.items():
    df = yf.download(ticker, period="1d", interval="1m", progress=False)

    # Fix multi-index columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    data[name] = df

# Metric layout
cols = st.columns(len(assets))

for i, (name, df) in enumerate(data.items()):

    if df.empty or len(df) < 6:
        with cols[i]:
            st.metric(label=name, value="No Data")
        continue

    price = df["Close"].iloc[-1]
    prev = df["Close"].iloc[-2]
    week = df["Close"].iloc[-6]

    daily_change = ((price - prev) / prev) * 100
    weekly_change = ((price - week) / week) * 100

    with cols[i]:
        st.metric(
            label=name,
            value=f"{price:.2f}",
            delta=f"{daily_change:.2f}%"
        )
        st.caption(f"Weekly: {weekly_change:.2f}%")

# Charts
for name, df in data.items():

    if df.empty:
        continue

    fig = px.line(
        df,
        x=df.index,
        y="Close",
        title=f"{name} (1 Month)"
    )

    st.plotly_chart(fig, use_container_width=True)

# Risk signal
if "Gold" in data and "S&P 500" in data:

    gold = data["Gold"]["Close"]
    sp = data["S&P 500"]["Close"]

    if len(gold) > 1 and len(sp) > 1:
        if gold.iloc[-1] > gold.iloc[-2] and sp.iloc[-1] < sp.iloc[-2]:
            st.warning("⚠ Risk-Off Signal: Gold rising while stocks falling")