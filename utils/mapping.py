import pandas as pd
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "brand_generic.csv"

_df = pd.read_csv(CSV_PATH)
_df["key"] = _df["brand"].str.lower().str.strip()


def brand_list():
    return sorted(_df["brand"].tolist())


def to_generic(name: str):
    """Returns (generic, us_name). Falls back to the input if not found."""
    key = name.lower().strip()
    row = _df[_df["key"] == key]
    if row.empty:
        row = _df[_df["generic"].str.lower() == key]
    if row.empty:
        return key, key
    r = row.iloc[0]
    return r["generic"], r["us_name"]
