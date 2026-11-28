"""Convert the cleaned CSV (Task 1) into data.js, the compact data file the dashboard loads.

Run from the project root:  python src/build_data.py
"""
import json
from pathlib import Path

import pandas as pd

df = pd.read_csv("data/cleaned/cleaned_cafe_sales.csv", parse_dates=["transaction_date"])
items, pays, locs = (sorted(df[c].unique()) for c in ("item", "payment_method", "location"))
day = (df["transaction_date"] - pd.Timestamp("2023-01-01")).dt.days  # NaN when the date is missing


def num(v):
    return None if pd.isna(v) else float(v)


rows = [[items.index(r.item), num(r.quantity), num(r.price_per_unit), num(r.total_spent),
         pays.index(r.payment_method), locs.index(r.location), -1 if pd.isna(d) else int(d)]
        for r, d in zip(df.itertuples(), day)]
Path("dashboard/data.js").write_text("const DATA = " + json.dumps({"items": items, "pays": pays, "locs": locs, "rows": rows},
                           separators=(",", ":")) + ";\n", encoding="utf-8")
print(f"Wrote data.js with {len(rows):,} rows")
