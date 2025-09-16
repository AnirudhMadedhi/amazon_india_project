# 🛒 Amazon India: A Decade of Sales Analytics (2015–2025)

End-to-end project: data cleaning → EDA → SQL → Streamlit dashboard.

## 📦 Project Structure
```
amazon_india_project/
├── app/
│   ├── streamlit_app.py
│   └── pages/
│       ├── 1_Executive_Dashboard.py
│       ├── 2_Revenue_Analytics.py
│       ├── 3_Customer_Analytics.py
│       ├── 4_Product_Inventory.py
│       ├── 5_Operations_Logistics.py
│       └── 6_Advanced_Analytics.py
├── configs/
│   └── config.yaml
├── data/
│   └── README_DATA.md
├── notebooks/
│   └── EDA_guide.md
├── reports/
│   └── figures/  (auto-generated)
├── src/
│   ├── cleaning.py
│   ├── eda.py
│   ├── sql_loader.py
│   └── utils.py
├── requirements.txt
└── LICENSE
```

## 🚀 Quickstart

1) **Place raw CSVs** in `data/`:
   - `amazon_india_complete_2015_2025.csv`
   - `amazon_india_products_catalog.csv`
   - (optional) `amazon_india_YYYY.csv`

2) **Create virtual env & install deps**
```
pip install -r requirements.txt
```

3) **Run data cleaning**
```
python -m src.cleaning --input data/amazon_india_complete_2015_2025.csv --output data/amazon_cleaned.csv
```

4) **(Optional) Generate EDA figures + report**
```
python -m src.eda --input data/amazon_cleaned.csv --outdir reports/figures
```

5) **(Optional) Load to SQL (MySQL/Postgres)**
- Set credentials in `configs/config.yaml` or env vars.
```
python -m src.sql_loader --input data/amazon_cleaned.csv --table transactions
```

6) **Launch Streamlit dashboard**
```
streamlit run app/streamlit_app.py
```
Use the sidebar to filter by year, category, city, payment method, and Prime status.

## 🧾 License
MIT
