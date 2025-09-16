import pandas as pd
import streamlit as st
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

st.set_page_config(page_title="Advanced Analytics", layout="wide")

@st.cache_data
def load_data(path="data/amazon_cleaned.csv"):
    return pd.read_csv(path, parse_dates=["order_date"])

df = load_data()
if df is None:
    st.error("Cleaned dataset not found.")
    st.stop()

st.title("🤖 Advanced Analytics (Q26–Q30)")

# Filters
years = sorted(df["order_date"].dt.year.dropna().unique().tolist())
year_sel = st.sidebar.multiselect("Year", years, default=years)
q = df[df["order_date"].dt.year.isin(year_sel)] if year_sel else df.copy()

# Q26: Sales forecasting (simple linear trend on yearly revenue)
st.subheader("Sales Forecasting (Q26)")
yearly = q.groupby(q["order_date"].dt.year)["final_amount_inr"].sum().reset_index().rename(columns={"order_date":"year","final_amount_inr":"revenue"})
if len(yearly) >= 3:
    X = yearly["year"].values.reshape(-1,1)
    y = yearly["revenue"].values
    model = LinearRegression().fit(X,y)
    future_years = np.arange(yearly["year"].max()+1, yearly["year"].max()+4).reshape(-1,1)
    preds = model.predict(future_years)
    forecast_df = pd.DataFrame({"year":future_years.flatten(),"forecast_revenue":preds.astype(int)})
    st.dataframe(forecast_df.style.format({"forecast_revenue":"{:,}"}))
    st.line_chart(pd.concat([yearly.set_index("year")["revenue"], forecast_df.set_index("year")["forecast_revenue"]], axis=0))
else:
    st.info("Not enough yearly points for forecasting.")

# Q27: Market intelligence placeholder (competitor tracking)
st.subheader("Market Intelligence (Q27)")
st.write("Competitor tracking requires external data. Placeholder shows brand growth as proxy.")
if "brand" in q.columns:
    brand_trend = q.groupby([q["order_date"].dt.year,"brand"])["final_amount_inr"].sum().unstack(fill_value=0)
    st.dataframe(brand_trend.head(10))
else:
    st.info("Brand data missing.")

# Q28: Cross-sell / association simple approach (co-purchase pairs)
st.subheader("Cross-sell & Association (Q28)")
if "customer_id" in q.columns and "product_id" in q.columns:
    sample = q[["customer_id","product_id"]].drop_duplicates()
    # build simplistic co-purchase counts for top products
    top_products = q["product_id"].value_counts().head(30).index.tolist()
    sample = sample[sample["product_id"].isin(top_products)]
    pairs = sample.merge(sample, on="customer_id")
    pairs = pairs[pairs["product_id_x"] != pairs["product_id_y"]]
    pair_counts = pairs.groupby(["product_id_x","product_id_y"]).size().reset_index(name="count").sort_values("count", ascending=False)
    st.dataframe(pair_counts.head(30))
else:
    st.info("Insufficient data for cross-sell.")

# Q29: Seasonal planning (show monthly seasonality)
st.subheader("Seasonal Planning (Q29)")
monthly = q.groupby(q["order_date"].dt.month)["final_amount_inr"].sum()
st.bar_chart(monthly)

# Q30: BI Command Center (summary KPIs + alerts)
st.subheader("BI Command Center (Q30)")
kpis = {
    "Total Revenue": q["final_amount_inr"].sum(),
    "Orders": q["transaction_id"].nunique() if "transaction_id" in q.columns else q.shape[0],
    "Active Customers": q["customer_id"].nunique()
}
cols = st.columns(len(kpis))
for c,(k,v) in zip(cols, kpis.items()):
    c.metric(k, f"{v:,.0f}")

# Simple alert example: if revenue in latest month below historical avg -> warn
latest_month = q["order_date"].dt.to_period("M").max()
if latest_month is not None:
    latest_rev = q[q["order_date"].dt.to_period("M")==latest_month]["final_amount_inr"].sum()
    hist_avg = q.groupby(q["order_date"].dt.to_period("M"))["final_amount_inr"].sum().mean()
    if latest_rev < hist_avg*0.8:
        st.warning("⚠️ Latest month revenue is significantly below historical monthly average.")
    else:
        st.success("Latest month revenue within normal range.")
