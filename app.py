import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(page_title="GTA 6 × TTWO Stock Analysis", layout="wide")

# ----------------------
# Load Data
# ----------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/TTWO.csv")
    df.rename(columns={"DlyCalDt": "Date", "DlyPrc": "Close"}, inplace=True)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date")
    df["Return"] = df["Close"].pct_change()
    return df


df = load_data()

# ----------------------
# Events
# ----------------------
events = [
    {"date": "2022-02-04", "label": "Development Confirmed", "type": "Positive"},
    {"date": "2022-09-18", "label": "Massive Leak", "type": "Negative"},
    {"date": "2023-12-04", "label": "Trailer 1", "type": "Positive"},
    {"date": "2025-02-06", "label": "Launch Window Confirmed", "type": "Positive"},
    {"date": "2025-05-06", "label": "Trailer 2 + Delay", "type": "Mixed"},
    {"date": "2025-11-06", "label": "Second Delay", "type": "Negative"},
]

color_map = {
    "Positive": "green",
    "Negative": "red",
    "Mixed": "orange"
}

# ----------------------
# Sidebar
# ----------------------
st.sidebar.title("Controls")
start_date, end_date = st.sidebar.date_input(
    "Select Date Range",
    value=(datetime(2021, 1, 4), datetime(2025, 12, 31))
)

filtered_df = df[(df["Date"] >= pd.to_datetime(start_date)) & (df["Date"] <= pd.to_datetime(end_date))]

# ----------------------
# Tabs
# ----------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Price Trends",
    "📊 Event Impact",
    "📉 Volatility",
    "📋 Data & Methodology"
])

# ----------------------
# TAB 1: PRICE
# ----------------------
with tab1:
    st.header("TTWO Price Trend")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=filtered_df["Date"], y=filtered_df["Close"], mode="lines", name="Price"))

    for e in events:
        event_date = pd.to_datetime(e["date"])
        fig.add_vline(
            x=event_date.to_pydatetime(),
            line=dict(color=color_map[e["type"]], dash="dash")
        )

    st.plotly_chart(fig, use_container_width=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Start Price", f"{filtered_df['Close'].iloc[0]:.2f}")
    col2.metric("End Price", f"{filtered_df['Close'].iloc[-1]:.2f}")
    total_return = (filtered_df['Close'].iloc[-1] / filtered_df['Close'].iloc[0] - 1) * 100
    col3.metric("Total Return", f"{total_return:.2f}%")
    col4.metric("Max Price", f"{filtered_df['Close'].max():.2f}")

# ----------------------
# TAB 2: EVENT IMPACT
# ----------------------
with tab2:
    st.header("Event Impact Analysis")

    window = st.slider("Event Window (Days)", 3, 15, 5)

    results = []

    for e in events:
        event_date = pd.to_datetime(e["date"])
        before = df[df["Date"] <= event_date].tail(1)
        after = df[df["Date"] >= event_date + timedelta(days=window)].head(1)

        if not before.empty and not after.empty:
            pct_change = (after["Close"].values[0] / before["Close"].values[0] - 1) * 100
            results.append({
                "Event": e["label"],
                "Impact (%)": pct_change,
                "Type": e["type"]
            })

    res_df = pd.DataFrame(results)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=res_df["Impact (%)"],
        y=res_df["Event"],
        orientation="h",
        marker_color=[color_map[t] for t in res_df["Type"]]
    ))

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(res_df)

# ----------------------
# TAB 3: VOLATILITY
# ----------------------
with tab3:
    st.header("Volatility Analysis")

    event_returns = []

    for e in events:
        event_date = pd.to_datetime(e["date"])
        window_df = df[(df["Date"] >= event_date - timedelta(days=10)) &
                       (df["Date"] <= event_date + timedelta(days=10))]
        event_returns.extend(window_df["Return"].dropna().tolist())

    calm_returns = df[~df["Return"].isin(event_returns)]["Return"].dropna()

    event_vol = np.std(event_returns)
    calm_vol = np.std(calm_returns)

    col1, col2 = st.columns(2)
    col1.metric("Event Volatility", f"{event_vol:.4f}")
    col2.metric("Calm Volatility", f"{calm_vol:.4f}")

    fig = go.Figure()
    fig.add_trace(go.Histogram(x=df["Return"].dropna()))
    st.plotly_chart(fig, use_container_width=True)

# ----------------------
# TAB 4: INFO
# ----------------------
with tab4:
    st.header("Data & Methodology")

    st.markdown("""
    **Data Source**: CRSP Daily Stock File (WRDS)

    **Methodology**:
    - Daily Return = pct_change()
    - Event Impact = Price change over selected window
    - Volatility = Standard deviation of returns

    **Limitations**:
    - No market benchmark included
    - Event windows may capture unrelated news
    - Correlation does not imply causation
    """)

    st.subheader("Event Timeline")
    st.table(pd.DataFrame(events))
