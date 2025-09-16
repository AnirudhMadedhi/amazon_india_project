import pandas as pd
import streamlit as st
import numpy as np

st.set_page_config(page_title="Product & Inventory", layout="wide")

@st.cache_data
def load_data(path="data/amazon_cleaned.csv"):
    return pd.read_csv(path, parse_dates=["order_date"])

df = load_data()
if df is None:
    st.error("Cleaned dataset not found.")
    st.stop()

st.title("📦 Product & Inventory Analytics (Q16–Q20)")

# Filters
years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)
q = df[df["order_date"].dt.year.isin(year_sel)] if year_sel else df.copy()

# Q16: Product Performance (top by revenue, units, rating, returns)
st.subheader("Top Products (Q16)")
if "product_name" in q.columns:
    prod = q.groupby(["product_id","product_name"]).agg(
        revenue=("final_amount_inr","sum"),
        units=("transaction_id","count"),
        avg_rating=("product_rating","mean")
    ).sort_values("revenue", ascending=False).reset_index()
    st.dataframe(prod.head(30).style.format({"revenue":"{:,}","units":"{:,}","avg_rating":"{:.2f}"}))
    st.bar_chart(prod.set_index("product_name")["revenue"].head(15))
else:
    st.info("Product data missing.")

# Q17: Brand analytics
st.subheader("Brand Performance (Q17)")
if "brand" in q.columns:
    brand = q.groupby("brand")["final_amount_inr"].sum().sort_values(ascending=False)
    st.dataframe(brand.head(30).rename("revenue").reset_index().style.format({"revenue":"{:,}"}))
    st.bar_chart(brand.head(15))
else:
    st.info("Brand column missing.")

# Q18: Inventory optimization proxies (turnover by product if stock info absent)
st.subheader("Inventory Signals (Q18)")
st.write("If inventory/stock columns are absent, we use units sold as proxy for turnover.")
if "product_id" in q.columns:
    turnover = q.groupby("product_id")["transaction_id"].count().sort_values(ascending=False)
    st.dataframe(turnover.head(50).reset_index().rename(columns={"transaction_id":"units_sold"}))
else:
    st.info("product_id missing.")

# Q19: Ratings & Reviews impact (Q19)
st.subheader("Ratings vs Revenue (Q19)")
if "product_rating" in q.columns:
    rating_rev = q.groupby("product_rating")["final_amount_inr"].sum()
    st.line_chart(rating_rev)
else:
    st.info("product_rating missing.")

# Q20: New product launch tracking (by launch_year if available)
st.subheader("New Product Launches (Q20)")
if "launch_year" in q.columns:
    launches = q.groupby("launch_year")["product_id"].nunique().sort_index()
    st.bar_chart(launches)
else:
    st.info("launch_year not in product catalog.")
