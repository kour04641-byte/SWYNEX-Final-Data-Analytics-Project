"""Dataset-specific rules for the Kaggle 'Cafe Sales - Dirty Data for Cleaning Training' file.

The data has two built-in relationships we can use to repair gaps without guessing:
  1. each menu item always has the same price
  2. total_spent = quantity x price_per_unit (verified on every complete row)
"""
from __future__ import annotations

import pandas as pd

MENU = {"Coffee": 2.0, "Tea": 1.5, "Cookie": 1.0, "Cake": 3.0,
        "Juice": 3.0, "Salad": 5.0, "Sandwich": 4.0, "Smoothie": 4.0}
# 3.0 (Cake/Juice) and 4.0 (Sandwich/Smoothie) are shared, so only these prices identify an item.
UNIQUE_PRICE_ITEM = {1.0: "Cookie", 1.5: "Tea", 2.0: "Coffee", 5.0: "Salad"}


def apply(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    stats = {"price_from_item": 0, "total_from_qty_x_price": 0, "quantity_from_total_div_price": 0,
             "price_from_total_div_qty": 0, "item_from_unique_price": 0}
    for _ in range(3):  # repairs can unlock each other, so repeat until nothing changes
        before = sum(stats.values())
        m = df["price_per_unit"].isna() & df["item"].map(MENU).notna()
        df.loc[m, "price_per_unit"] = df["item"].map(MENU)[m]
        stats["price_from_item"] += int(m.sum())

        m = df["total_spent"].isna() & df["quantity"].notna() & df["price_per_unit"].notna()
        df.loc[m, "total_spent"] = df["quantity"][m] * df["price_per_unit"][m]
        stats["total_from_qty_x_price"] += int(m.sum())

        m = df["quantity"].isna() & df["total_spent"].notna() & df["price_per_unit"].notna()
        df.loc[m, "quantity"] = df["total_spent"][m] / df["price_per_unit"][m]
        stats["quantity_from_total_div_price"] += int(m.sum())

        m = df["price_per_unit"].isna() & df["total_spent"].notna() & df["quantity"].notna()
        df.loc[m, "price_per_unit"] = df["total_spent"][m] / df["quantity"][m]
        stats["price_from_total_div_qty"] += int(m.sum())

        m = df["item"].isna() & df["price_per_unit"].map(UNIQUE_PRICE_ITEM).notna()
        df.loc[m, "item"] = df["price_per_unit"].map(UNIQUE_PRICE_ITEM)[m]
        stats["item_from_unique_price"] += int(m.sum())
        if sum(stats.values()) == before:
            break

    full = df[["quantity", "price_per_unit", "total_spent"]].notna().all(axis=1)
    bad = ((df["quantity"] * df["price_per_unit"] - df["total_spent"]).abs() > 1e-9) & full
    stats["rows_failing_total_check"] = int(bad.sum())
    return df, stats
