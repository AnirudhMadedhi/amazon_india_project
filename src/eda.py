"""
Generate EDA figures and a markdown summary for the cleaned dataset.
Usage:
  python -m src.eda --input data/amazon_cleaned.csv --outdir reports/figures
"""
import argparse
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
plt.rcParams["figure.figsize"] = (10, 5)

PLOTS = []

def ensure_dir(d):
    os.makedirs(d, exist_ok=True)

def save_plot(path):
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    PLOTS.append(path)
    plt.close()

def revenue_trend(df, outdir):
    ts = df.copy()
    ts["year"] = pd.to_datetime(ts["order_date"]).dt.year
    g = ts.groupby("year")["final_amount_inr"].sum().reset_index()
    g["YoY_%"] = g["final_amount_inr"].pct_change()*100
    g.to_csv(os.path.join(outdir, "revenue_by_year.csv"), index=False)

    plt.figure()
    plt.plot(g["year"], g["final_amount_inr"], marker="o")
    for _, r in g.iterrows():
        plt.text(r["year"], r["final_amount_inr"], f'{r["YoY_%"]:.1f}%', fontsize=8)
    plt.title("Revenue by Year & YoY %")
    plt.xlabel("Year"); plt.ylabel("Revenue (INR)")
    save_plot(os.path.join(outdir, "revenue_by_year.png"))

def monthly_heatmap(df, outdir):
    dt = pd.to_datetime(df["order_date"])
    pivot = df.groupby([dt.dt.year, dt.dt.month])["final_amount_inr"].sum().unstack(fill_value=0)
    plt.figure()
    plt.imshow(pivot, aspect="auto")
    plt.title("Monthly Sales Heatmap")
    plt.xlabel("Month"); plt.ylabel("Year")
    plt.xticks(range(12), range(1,13))
    plt.yticks(range(len(pivot.index)), pivot.index)
    save_plot(os.path.join(outdir, "monthly_heatmap.png"))

def payment_evolution(df, outdir):
    dt = pd.to_datetime(df["order_date"])
    g = df.groupby([dt.dt.year, "payment_method"])["final_amount_inr"].sum().reset_index()
    pivot = g.pivot(index="order_date", columns="payment_method", values="final_amount_inr")
    # Fix index name
    pivot.index.name = "year"
    pivot = pivot.sort_index()
    plt.figure()
    for c in pivot.columns:
        plt.plot(pivot.index, pivot[c], marker="o", label=c)
    plt.legend()
    plt.title("Payment Methods Evolution (Revenue share)")
    plt.xlabel("Year"); plt.ylabel("Revenue (INR)")
    save_plot(os.path.join(outdir, "payment_evolution.png"))

def prime_vs_nonprime(df, outdir):
    g = df.groupby("is_prime_member")["final_amount_inr"].agg(["count","sum","mean"]).reset_index()
    g.to_csv(os.path.join(outdir, "prime_vs_nonprime.csv"), index=False)
    plt.figure()
    plt.bar(["Non-Prime","Prime"], g["sum"] if True in g["is_prime_member"].values else [g.loc[g["is_prime_member"]==False,"sum"].sum(), 0])
    plt.title("Prime vs Non-Prime Revenue")
    plt.xlabel("Segment"); plt.ylabel("Revenue (INR)")
    save_plot(os.path.join(outdir, "prime_vs_nonprime.png"))

def category_performance(df, outdir):
    g = df.groupby("category")["final_amount_inr"].sum().sort_values(ascending=False).head(15)
    plt.figure()
    g.plot(kind="bar")
    plt.title("Top Categories by Revenue")
    plt.xlabel("Category"); plt.ylabel("Revenue (INR)")
    save_plot(os.path.join(outdir, "top_categories.png"))

def run(input_path, outdir):
    ensure_dir(outdir)
    df = pd.read_csv(input_path, parse_dates=["order_date"])
    revenue_trend(df, outdir)
    monthly_heatmap(df, outdir)
    payment_evolution(df, outdir)
    prime_vs_nonprime(df, outdir)
    category_performance(df, outdir)

    # Write a small markdown summary
    md = "# EDA Summary\n\n"
    md += "- Generated figures:\n"
    for p in PLOTS:
        md += f"  - {os.path.basename(p)}\n"
    open(os.path.join(outdir, "EDA_SUMMARY.md"), "w").write(md)
    print(f"Saved EDA outputs to {outdir}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()
    run(args.input, args.outdir)
