import os
import pandas as pd
import streamlit as st
import numpy as np

st.set_page_config(page_title="Revenue Analytics", layout="wide")

@st.cache_data
def load_data(path="data/amazon_cleaned.csv"):
    return pd.read_csv(path, parse_dates=["order_date"])

df = load_data()
if df is None:
    st.error("Cleaned dataset not found. Run cleaning pipeline.")
    st.stop()

st.title("💵 Revenue Analytics (Q6–Q10)")

# Sidebar filters
years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)
cat_sel = st.sidebar.multiselect("Category", sorted(df["category"].dropna().unique().tolist()))
city_sel = st.sidebar.multiselect("City", sorted(df["customer_city"].dropna().unique().tolist()))
prime_sel = st.sidebar.selectbox("Prime", ["All","Prime","Non-Prime"], index=0)

q = df[df["order_date"].dt.year.isin(year_sel)] if year_sel else df.copy()
if cat_sel: q = q[q["category"].isin(cat_sel)]
if city_sel: q = q[q["customer_city"].isin(city_sel)]
if prime_sel != "All":
    q = q[q["is_prime_member"] == (prime_sel == "Prime")]

# Q6: Revenue Trend Analysis (monthly/quarterly/yearly + YoY)
st.subheader("Revenue Trends & YoY (Q6)")
yearly = q.groupby(q["order_date"].dt.year)["final_amount_inr"].sum().rename_axis("year").reset_index()
yearly["YoY%"] = yearly["final_amount_inr"].pct_change()*100
st.dataframe(yearly.style.format({"final_amount_inr":"{:,}", "YoY%":"{:.2f}%"}))
st.line_chart(yearly.set_index("year")["final_amount_inr"])

# Monthly/quarterly
st.subheader("Monthly & Quarterly Patterns")
monthly = q.groupby(q["order_date"].dt.to_period("M"))["final_amount_inr"].sum()
st.line_chart(monthly.rename_axis("year_month").astype(int))

quarterly = q.groupby(q["order_date"].dt.to_period("Q"))["final_amount_inr"].sum()
st.bar_chart(quarterly.rename_axis("year_quarter").astype(int))

st.markdown("---")

# Q7: Category Performance (treemap alternative: bar)
st.subheader("Category Performance (Q7)")
cat_rev = q.groupby("category")["final_amount_inr"].sum().sort_values(ascending=False)
st.dataframe(cat_rev.head(20).rename("revenue").reset_index().style.format({"revenue":"{:,}"}))
st.bar_chart(cat_rev.head(15))

# Q8: Geographic Revenue Analysis
st.subheader("Geographic Revenue (Q8)")
if "customer_state" in q.columns:
    state_rev = q.groupby("customer_state")["final_amount_inr"].sum().sort_values(ascending=False)
    st.dataframe(state_rev.head(30).rename("revenue").reset_index().style.format({"revenue":"{:,}"}))
    st.bar_chart(state_rev.head(15))
else:
    st.info("State column missing. Showing top cities instead.")
    city_rev = q.groupby("customer_city")["final_amount_inr"].sum().sort_values(ascending=False)
    st.bar_chart(city_rev.head(15))

st.markdown("---")

# Q9: Festival Sales Impact
st.subheader("Festival Sales Impact (Q9)")
if "is_festival_sale" in q.columns and "festival_name" in q.columns:
    fest = q.groupby(["is_festival_sale","festival_name"])["final_amount_inr"].sum().reset_index()
    st.dataframe(fest.sort_values("final_amount_inr", ascending=False).head(30).style.format({"final_amount_inr":"{:,}"}))
    # simple before/during/after logic: compare monthly avg when festival flag true vs same month else
    fm = q.copy()
    fm["month"] = fm["order_date"].dt.month
    festival_monthly = fm.groupby(["month","is_festival_sale"])["final_amount_inr"].sum().unstack(fill_value=0)
    st.line_chart(festival_monthly)
else:
    st.info("Festival flags not present in data; consider enriching dataset.")

st.markdown("---")

# Q10: Price vs Demand (scatter + correlation)
st.subheader("Price vs Demand / Elasticity (Q10)")
if "original_price_inr" in q.columns:
    price_vol = q.groupby("product_id").agg({"original_price_inr":"mean","transaction_id":"count"}).rename(columns={"transaction_id":"units_sold"})
    price_vol = price_vol[price_vol["units_sold"]>0]
    st.write("Correlation (price, units_sold):", price_vol["original_price_inr"].corr(price_vol["units_sold"]))
    st.dataframe(price_vol.sort_values("units_sold", ascending=False).head(20).style.format({"original_price_inr":"{:.2f}","units_sold":"{:,}"}))
    st.altair_chart((st.altair.Chart(price_vol.reset_index()).mark_circle().encode(
        x="original_price_inr", y="units_sold", tooltip=["product_id","original_price_inr","units_sold"]
    ).interactive()))
else:
    st.info("Price column missing.")
