"""
Load cleaned CSV into SQL (MySQL/Postgres) using SQLAlchemy.
Usage:
  python -m src.sql_loader --input data/amazon_cleaned.csv --table transactions
"""
import argparse
import os
import pandas as pd
import yaml
from sqlalchemy import create_engine

def make_engine(cfg):
    dialect = cfg["database"]["dialect"]
    host = cfg["database"]["host"]
    port = cfg["database"]["port"]
    user = cfg["database"]["user"]
    password = cfg["database"]["password"]
    db = cfg["database"]["database"]
    url = f"{dialect}://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url, pool_pre_ping=True)

def run(input_path, table, config_path="configs/config.yaml", if_exists="append", chunksize=100000):
    with open(config_path, "r") as f:
        cfg = yaml.safe_load(f)
    engine = make_engine(cfg)
    df = pd.read_csv(input_path)
    df.to_sql(table, engine, if_exists=if_exists, index=False, chunksize=chunksize)
    print(f"Loaded {len(df)} rows into table '{table}'.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--config", default="configs/config.yaml")
    args = ap.parse_args()
    run(args.input, args.table, args.config)
