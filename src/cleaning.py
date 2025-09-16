"""
Data cleaning pipeline for Amazon India dataset (2015–2025).
Usage:
  python -m src.cleaning --input data/amazon_india_complete_2015_2025.csv --output data/amazon_cleaned.csv
"""
import argparse
import pandas as pd
import numpy as np
import re
from .utils import standardize_date, to_inr_numeric, parse_rating, CITY_MAP, BOOL_MAP, PAY_MAP

PRICE_COLS = ["original_price_inr", "final_amount_inr", "delivery_charges", "discount_percent"]
BOOL_COLS = ["is_prime_member", "is_prime_eligible", "is_festival_sale"]
KEY_COLS = ["transaction_id", "customer_id", "product_id", "order_date", "final_amount_inr"]

def clean_dates(df: pd.DataFrame) -> pd.DataFrame:
    if "order_date" in df.columns:
        df["order_date"] = standardize_date(df["order_date"])
    return df

def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    for col in PRICE_COLS:
        if col in df.columns:
            df[col] = df[col].apply(to_inr_numeric)
    # Fix obvious decimal errors: values 100x expected -> divide where needed heuristically
    if "final_amount_inr" in df.columns:
        q99 = df["final_amount_inr"].quantile(0.99)
        df.loc[df["final_amount_inr"] > q99 * 5, "final_amount_inr"] = df["final_amount_inr"] / 100.0
    return df

def clean_ratings(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["customer_rating", "product_rating"]:
        if col in df.columns:
            df[col] = df[col].apply(parse_rating)
            df.loc[(df[col] < 1) | (df[col] > 5), col] = np.nan
    return df

def clean_cities(df: pd.DataFrame) -> pd.DataFrame:
    if "customer_city" in df.columns:
        ser = df["customer_city"].astype(str).str.strip().str.lower()
        ser = ser.replace(CITY_MAP)
        df["customer_city"] = ser.str.title()
    return df

def clean_booleans(df: pd.DataFrame) -> pd.DataFrame:
    for col in BOOL_COLS:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower().map(BOOL_MAP)
    return df

def clean_categories(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["category", "subcategory", "brand"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
    return df

def clean_delivery_days(df: pd.DataFrame) -> pd.DataFrame:
    if "delivery_days" in df.columns:
        def parse_days(v):
            if pd.isna(v):
                return np.nan
            s = str(v).lower()
            if "same" in s:
                return 0
            nums = re.findall(r"\d+", s)
            if nums:
                return int(nums[0])
            return np.nan
        df["delivery_days"] = df["delivery_days"].apply(parse_days)
        df.loc[df["delivery_days"] < 0, "delivery_days"] = np.nan
        df.loc[df["delivery_days"] > 30, "delivery_days"] = np.nan
    return df

def handle_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    # Drop exact duplicate transactions by transaction_id (keep first)
    if "transaction_id" in df.columns:
        df = df.drop_duplicates(subset=["transaction_id"], keep="first")
    # Near-duplicate heuristic: same (customer, product, date, amount) -> keep earliest row
    cols = ["customer_id", "product_id", "order_date", "final_amount_inr"]
    avail = [c for c in cols if c in df.columns]
    if len(avail) >= 3:
        df = df.sort_values(by=avail + (["transaction_id"] if "transaction_id" in df.columns else [])).drop_duplicates(subset=avail, keep="first")
    return df

def clean_payments(df: pd.DataFrame) -> pd.DataFrame:
    if "payment_method" in df.columns:
        s = df["payment_method"].astype(str).str.strip().str.lower()
        s = s.replace(PAY_MAP)
        df["payment_method"] = s.str.title()
    return df

def final_tidy(df: pd.DataFrame) -> pd.DataFrame:
    # Remove rows with missing critical fields
    if "order_date" in df.columns:
        df = df[df["order_date"].notna()]
    if "final_amount_inr" in df.columns:
        df = df[df["final_amount_inr"].notna() & (df["final_amount_inr"] >= 0)]
    return df

def clean_pipeline(input_path: str, output_path: str) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    print(f"Loaded: {df.shape}")
    df = (df.pipe(clean_dates)
            .pipe(clean_prices)
            .pipe(clean_ratings)
            .pipe(clean_cities)
            .pipe(clean_booleans)
            .pipe(clean_categories)
            .pipe(clean_delivery_days)
            .pipe(handle_duplicates)
            .pipe(clean_payments)
            .pipe(final_tidy))
    print(f"Cleaned: {df.shape}")
    df.to_csv(output_path, index=False)
    print(f"Saved cleaned dataset → {output_path}")
    return df

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    clean_pipeline(args.input, args.output)
