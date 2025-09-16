import pandas as pd
import streamlit as st
import numpy as np

st.set_page_config(page_title="Operations & Logistics", layout="wide")

@st.cache_data
def load_data(path="data/amazon_cleaned.csv"):
    return pd.read_csv(path, parse_dates=["order_date"])

df = load_data()
if df is None:
    st.error("Cleaned dataset not found.")
    st.stop()

st.title("🚚 Operations & Logistics (Q21–Q25)")

# Filters
years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)
q = df[df["order_date"].dt.year.isin(year_sel)] if year_sel else df.copy()

# Q21: Delivery performance
st.subheader("Delivery Performance (Q21)")
if "delivery_days" in q.columns:
    st.write("Delivery days distribution (counts)")
    st.bar_chart(q["delivery_days"].dropna().value_counts().sort_index())
    # On-time (example threshold 3 days)
    on_time = (q["delivery_days"] <= 3).mean()
    st.metric("On-time % (<=3 days)", f"{on_time*100:.2f}%")
else:
    st.info("delivery_days not available.")

# Q22: Payment analytics
st.subheader("Payment Methods & Trends (Q22)")
if "payment_method" in q.columns:
    p = q.groupby("payment_method")["final_amount_inr"].sum().sort_values(ascending=False)
    st.dataframe(p.reset_index().rename(columns={"final_amount_inr":"revenue"}).style.format({"revenue":"{:,}"}))
    st.bar_chart(p)
else:
    st.info("payment_method missing.")

# Q23: Returns and cancellations
st.subheader("Returns & Cancellations (Q23)")
if "return_status" in q.columns:
    returns = q.groupby("return_status")["transaction_id"].count().sort_values(ascending=False)
    st.dataframe(returns.reset_index().rename(columns={"transaction_id":"count"}))
    st.bar_chart(returns)
else:
    st.info("return_status missing.")

# Q24: Customer service / resolution (if available)
st.subheader("Customer Service Metrics (Q24)")
if "customer_service_response_time" in q.columns:
    rt = q["customer_service_response_time"].dropna().astype(float)
    st.write("Avg response time:", rt.mean())
    st.histogram(rt)
else:
    st.info("Customer service columns not found.")

# Q25: Supply chain / vendor (if supplier info exists)
st.subheader("Supply Chain Signals (Q25)")
if "supplier_id" in q.columns:
    sup = q.groupby("supplier_id")["final_amount_inr"].sum().sort_values(ascending=False)
    st.dataframe(sup.head(20).reset_index().style.format({"final_amount_inr":"{:,}"}))
else:
    st.info("Supplier data not available. Use product catalog for vendor insights.")
