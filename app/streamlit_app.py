import os
import yaml
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Amazon India Analytics (2015–2025)", layout="wide")

@st.cache_data
def load_config(path="configs/config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

@st.cache_data
def load_data(path):
    df = pd.read_csv(path, parse_dates=["order_date"])
    return df

cfg = load_config()
DATA_FILE = cfg["app"]["data_file"]
st.title("🛒 Amazon India: A Decade of Sales Analytics")
st.caption("Interactive analytics on cleaned transactional data (2015–2025)")

if not os.path.exists(DATA_FILE):
    st.warning(f"Data file not found: `{DATA_FILE}`. Please run cleaning and place the file.")
    st.stop()

df = load_data(DATA_FILE)

# Sidebar Filters
with st.sidebar:
    st.header("Filters")
    years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
    year_sel = st.multiselect("Year", years, default=years)
    cat_sel = st.multiselect("Category", sorted(df["category"].dropna().unique().tolist()))
    city_sel = st.multiselect("City", sorted(df["customer_city"].dropna().unique().tolist()))
    pay_sel = st.multiselect("Payment", sorted(df["payment_method"].dropna().unique().tolist()))
    prime_sel = st.selectbox("Prime Member", options=["All", "Prime", "Non-Prime"], index=0)

q = df[df["order_date"].dt.year.isin(year_sel)]
if cat_sel: q = q[q["category"].isin(cat_sel)]
if city_sel: q = q[q["customer_city"].isin(city_sel)]
if pay_sel: q = q[q["payment_method"].isin(pay_sel)]
if prime_sel != "All":
    q = q[q["is_prime_member"] == (prime_sel == "Prime")]

# KPIs
col1, col2, col3, col4 = st.columns(4)
total_rev = q["final_amount_inr"].sum()
orders = len(q)
aov = (q["final_amount_inr"].sum() / orders) if orders else 0
active_customers = q["customer_id"].nunique()

col1.metric("Total Revenue (INR)", f"{total_rev:,.0f}")
col2.metric("Orders", f"{orders:,}")
col3.metric("AOV (INR)", f"{aov:,.0f}")
col4.metric("Active Customers", f"{active_customers:,}")

st.divider()

# Charts (Plotly optional; use Streamlit built-ins for simplicity)
st.subheader("Revenue by Month")
q["year_month"] = q["order_date"].dt.to_period("M").astype(str)
st.line_chart(q.groupby("year_month")["final_amount_inr"].sum())

st.subheader("Top Categories")
st.bar_chart(q.groupby("category")["final_amount_inr"].sum().sort_values(ascending=False).head(15))

st.subheader("Payment Mix Over Time")
tmp = q.copy()
tmp["year"] = tmp["order_date"].dt.year
pmix = tmp.pivot_table(values="final_amount_inr", index="year", columns="payment_method", aggfunc="sum", fill_value=0)
st.area_chart(pmix)

st.subheader("Prime vs Non-Prime Revenue")
seg = q.groupby("is_prime_member")["final_amount_inr"].sum().rename({True:"Prime", False:"Non-Prime"})
st.bar_chart(seg)
