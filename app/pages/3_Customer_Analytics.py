import os
import pandas as pd
import streamlit as st
import numpy as np
from datetime import datetime

st.set_page_config(page_title="Customer Analytics", layout="wide")

@st.cache_data
def load_data(path="data/amazon_cleaned.csv"):
    return pd.read_csv(path, parse_dates=["order_date"])

df = load_data()
if df is None:
    st.error("Cleaned dataset not found.")
    st.stop()

st.title("🧑‍🤝‍🧑 Customer Analytics (Q11–Q15)")

# Filters
years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)
q = df[df["order_date"].dt.year.isin(year_sel)] if year_sel else df.copy()

# Q11: RFM (basic)
st.subheader("RFM Analysis (Q11)")
snapshot = q["order_date"].max() if not q.empty else pd.Timestamp(datetime.today())
rfm = q.groupby("customer_id").agg({
    "order_date": lambda x: (snapshot - x.max()).days,
    "transaction_id": "count",
    "final_amount_inr": "sum"
}).rename(columns={"order_date":"Recency","transaction_id":"Frequency","final_amount_inr":"Monetary"})
st.dataframe(rfm.describe().T)
st.dataframe(rfm.sort_values(["Monetary","Frequency"], ascending=False).head(50).style.format({"Recency":"{:.0f}","Frequency":"{:,}","Monetary":"{:,}"}))

# Q12: Customer Journey (cohort - retention simplified)
st.subheader("Cohort Retention (Q12)")
if "customer_id" in q.columns:
    q["order_period"] = q["order_date"].dt.to_period("M")
    cohort = q.groupby(["customer_id"])["order_period"].min().reset_index().rename(columns={"order_period":"cohort"})
    cohort_counts = cohort.groupby("cohort").size().rename("new_customers").reset_index()
    st.dataframe(cohort_counts.head(20))
else:
    st.info("Customer ids missing.")

# Q13: Prime membership analytics
st.subheader("Prime Membership (Q13)")
if "is_prime_member" in q.columns:
    pm = q.groupby("is_prime_member").agg({"transaction_id":"count","final_amount_inr":"sum"})
    pm = pm.rename(index={True:"Prime", False:"Non-Prime"})
    st.dataframe(pm.style.format({"transaction_id":"{:,}","final_amount_inr":"{:,}"}))
    st.bar_chart(pm["final_amount_inr"])
else:
    st.info("Prime membership not in dataset.")

# Q14: Retention / churn (basic)
st.subheader("Retention Overview (Q14)")
cust_orders = q.groupby("customer_id")["order_date"].nunique()
st.write("Active customers (orders>1):", (cust_orders>1).sum())
st.write("One-time buyers:", (cust_orders==1).sum())

# Q15: Demographics by age_group (if present)
st.subheader("Demographics & Behavior (Q15)")
if "age_group" in q.columns:
    age_pref = q.groupby("age_group")["final_amount_inr"].sum().sort_values(ascending=False)
    st.bar_chart(age_pref)
else:
    st.info("Age group not available.")
