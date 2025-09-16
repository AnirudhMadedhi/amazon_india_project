import pandas as pd
import numpy as np
import re
from typing import Optional

def standardize_date(series: pd.Series) -> pd.Series:
    """Standardize to pandas datetime (YYYY-MM-DD), invalid -> NaT"""
    return pd.to_datetime(series, errors="coerce", dayfirst=True)

def to_inr_numeric(val) -> Optional[float]:
    if pd.isna(val):
        return np.nan
    s = str(val)
    # Remove everything except digits and dot
    s = re.sub(r"[^0-9.]", "", s)
    try:
        return float(s) if s else np.nan
    except Exception:
        return np.nan

def parse_rating(val) -> Optional[float]:
    """Normalize to 1-5 scale for inputs like '4', '3/5', '2.5/5.0', '4 stars'"""
    if pd.isna(val):
        return np.nan
    v = str(val).lower().strip()
    try:
        if "/" in v:
            num, den = v.split("/")
            return float(num) / float(den) * 5
        if "star" in v:
            m = re.findall(r"[0-9.]+", v)
            return float(m[0]) if m else np.nan
        return float(v)
    except Exception:
        return np.nan

CITY_MAP = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "delhi": "Delhi",
    "new delhi": "Delhi",
}

BOOL_MAP = {
    "yes": True, "y": True, "1": True, True: True,
    "no": False, "n": False, "0": False, False: False
}

PAY_MAP = {
    "upi": "UPI", "phonepe": "UPI", "googlepay": "UPI", "gpay": "UPI",
    "credit card": "Credit Card", "cc": "Credit Card", "debit card": "Debit Card",
    "cod": "Cash on Delivery", "c.o.d": "Cash on Delivery", "cash on delivery": "Cash on Delivery",
    "netbanking": "NetBanking"
}
