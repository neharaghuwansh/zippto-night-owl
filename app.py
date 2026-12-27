import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl Dashboard", layout="wide")
st.title("Zippto Night Owl: Profitability & Experiment Dashboard")
st.caption("Since launch: 28 Sep 2026 to 22 Nov 2026 (56 nights, 16 night-enabled stores)")

@st.cache_data
def load_data():
    return pd.read_parquet("zippto_dashboard.parquet")

df = load_data()

# Sidebar Filters
st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
hour_bands = st.sidebar.multiselect("Hour Band", sorted(df["hour_band"].unique()), default=sorted(df["hour_band"].unique()))
weeks = st.sidebar.multiselect("Week (1-8)", sorted(df["week"].unique()), default=sorted(df["week"].unique()))
groups = st.sidebar.multiselect("Experiment Group", sorted(df["experiment_group"].unique()), default=sorted(df["experiment_group"].unique()))

f = df[
    df["city"].isin(cities) &
    df["hour_band"].isin(hour_bands) &
    df["week"].isin(weeks) &
    df["experiment_group"].isin(groups)
].copy()

if len(f) == 0:
    st.warning("No orders match these filters. Please select at least one option in each filter.")
    st.stop()

# KPI Row
orders = len(f)
gmv = f["gmv"].sum()
aov = f["gmv"].mean()
margin_per_order = f["margin"].mean()
on_time_pct = 100 * f["on_time"].mean()

cust_counts = f.groupby("customer_id").size()
repeat_rate = 100 * (cust_counts >= 2).mean()

c1, c2, c3 = st.columns(3)
c4, c5, c6 = st.columns(3)
c1.metric("Orders", f"{orders:,}")
c2.metric("GMV", f"₹{gmv/1e6:.2f}M")
c3.metric("AOV", f"₹{aov:.2f}")
c4.metric("Margin / Order", f"₹{margin_per_order:.2f}")
c5.metric("On-Time %", f"{on_time_pct:.2f}%")
c6.metric("Repeat Rate", f"{repeat_rate:.2f}%")

st.info(
    "**How night store cost is split:** each store's ₹2,300 per night is shared "
    "among that store's night orders on that date. Day orders get ₹0."
)

# Charts
col1, col2 = st.columns(2)
with col1:
    city_df = f.groupby(["city", "hour_band"], as_index=False).agg(
        orders=("order_id", "count"),
        avg_margin=("margin", "mean")
    )
    fig1 = px.bar(city_df, x="city", y="avg_margin", color="hour_band", barmode="group",
                  title="Avg Margin per Order by City & Hour Band (₹)", text_auto=".2f")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    wk_df = f[f["is_night"]].groupby(["week", "experiment_group"], as_index=False).agg(
        night_orders=("order_id", "count")
    )
    if len(wk_df) > 0:
        fig2 = px.line(wk_df, x="week", y="night_orders", color="experiment_group", markers=True,
                       title="Night Orders by Week & Experiment Group")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Select 'Night (00-04)' in Hour Band to see the weekly night experiment chart.")

# Drill-down: City -> Store
st.subheader("Drill-down: City to Store Performance")
drill_city = st.selectbox("Select a city to inspect its stores", sorted(f["city"].unique()))
store_df = f[f["city"] == drill_city].groupby("store_id", as_index=False).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    aov=("gmv", "mean"),
    avg_margin=("margin", "mean"),
    on_time_pct=("on_time", lambda s: 100 * s.mean())
).sort_values("avg_margin").round(2)
st.dataframe(store_df, use_container_width=True)
