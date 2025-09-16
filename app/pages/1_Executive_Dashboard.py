import os
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Executive Dashboard", layout="wide")

@st.cache_data
def load_data(path="data/amazon_cleaned.csv"):
    if os.path.exists(path):
        return pd.read_csv(path, parse_dates=["order_date"])
    return None

# Load data
df = load_data()
if df is None:
    st.error("Cleaned dataset not found. Please run cleaning pipeline first.")
    st.stop()

st.title("📊 Executive Dashboard")

# Sidebar filters
years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)

q = df[df["order_date"].dt.year.isin(year_sel)] if year_sel else df.copy()

# -----------------------
# Question 1: Executive Summary
# -----------------------
col1, col2, col3, col4, col5 = st.columns(5)

total_rev = q["final_amount_inr"].sum()
orders = len(q)
aov = total_rev / orders if orders else 0
active_customers = q["customer_id"].nunique()
rev_by_year = q.groupby(q["order_date"].dt.year)["final_amount_inr"].sum()
yoy_growth = rev_by_year.pct_change().mean() * 100 if len(rev_by_year) > 1 else 0

col1.metric("Total Revenue (INR)", f"{total_rev:,.0f}")
col2.metric("Orders", f"{orders:,}")
col3.metric("AOV (INR)", f"{aov:,.0f}")
col4.metric("Active Customers", f"{active_customers:,}")
col5.metric("Avg YoY Growth %", f"{yoy_growth:.2f}%")

st.divider()

# -----------------------
# Question 2: Real-time Business Performance Monitor
# -----------------------
this_month = pd.Timestamp.today().to_period("M")
q["year_month"] = q["order_date"].dt.to_period("M")
month_df = q[q["year_month"] == this_month]

st.subheader("📅 Real-time Performance (Current Month)")
col1, col2, col3 = st.columns(3)
col1.metric("Revenue (INR)", f"{month_df['final_amount_inr'].sum():,.0f}")
col2.metric("Orders", f"{len(month_df):,}")
col3.metric("New Customers", f"{month_df['customer_id'].nunique():,}")

st.divider()

# -----------------------
# Question 3: Strategic Overview (Market share, geo expansion)
# -----------------------
st.subheader("🌍 Geographic Expansion")
if "customer_city" in q.columns:
    city_rev = q.groupby("customer_city")["final_amount_inr"].sum().sort_values(ascending=False).head(10)
    st.bar_chart(city_rev)
else:
    st.info("No city data available for geographic analysis.")

st.divider()

# -----------------------
# Question 4: Financial Performance
# -----------------------
st.subheader("💰 Financial Performance")
if "category" in q.columns:
    cat_rev = q.groupby("category")["final_amount_inr"].sum().sort_values(ascending=False).head(10)
    st.bar_chart(cat_rev)
else:
    st.info("No category data available.")

st.divider()

# -----------------------
# Question 5: Growth Analytics
# -----------------------
st.subheader("📈 Growth Analytics")
yearly_rev = q.groupby(q["order_date"].dt.year)["final_amount_inr"].sum()
st.line_chart(yearly_rev)

st.caption("Executive Dashboard: Summarizes 5 key executive-level analytics questions.")
