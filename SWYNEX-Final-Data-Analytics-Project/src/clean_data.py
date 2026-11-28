"""Reusable data-cleaning pipeline: load -> clean -> save cleaned CSV + change report.

Usage:  python clean_data.py data/raw.csv data/cleaned.csv
"""
from __future__ import annotations

import argparse
import logging
import re
from pathlib import Path

import pandas as pd

log = logging.getLogger("cleaner")
NULL_TOKENS = {"", "na", "n/a", "nan", "null", "none", "unknown", "error", "?", "-", "--"}
MAX_CATEGORIES = 50          # columns with <= this many unique values are treated as categorical
TYPE_THRESHOLD = 0.9         # share of values that must parse to convert a column's type
MAX_MISSING_ROW_SHARE = 0.5  # rows missing more than this share of columns are dropped


def load(path: Path) -> pd.DataFrame:
    """Read every column as text first so nothing is silently mis-typed."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def snake_case(name: str) -> str:
    return re.sub(r"[^0-9a-z]+", "_", name.strip().lower()).strip("_")


def standardise_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={c: snake_case(c) for c in df.columns})


def normalise_text(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Trim spaces, collapse repeats, and turn placeholder tokens (N/A, ERROR...) into real nulls."""
    count = 0
    for col in df.columns:
        s = df[col].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
        mask = s.str.lower().isin(NULL_TOKENS) & s.notna()
        count += int(mask.sum())
        df[col] = s.mask(mask, pd.NA)
    return df, count


def convert_types(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, str], int]:
    """Convert columns to numeric or datetime when most values parse; count values that cannot."""
    converted: dict[str, str] = {}
    invalid = 0
    for col in df.columns:
        s = df[col]
        non_null = s.dropna()
        if non_null.empty:
            continue
        cleaned = s.str.replace(r"[,$₹%]", "", regex=True)
        num = pd.to_numeric(cleaned, errors="coerce")
        if num.notna().sum() / len(non_null) >= TYPE_THRESHOLD:
            invalid += int(s.notna().sum() - num.notna().sum())
            df[col] = num
            converted[col] = "numeric"
            continue
        if "date" in col or "time" in col:
            dt = pd.to_datetime(s, errors="coerce", format="mixed")
            if dt.notna().sum() / len(non_null) >= TYPE_THRESHOLD:
                invalid += int(s.notna().sum() - dt.notna().sum())
                df[col] = dt
                converted[col] = "datetime"
    return df, converted, invalid


def merge_inconsistent_categories(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Unify spellings that differ only by case (e.g. 'delhi', 'Delhi', 'DELHI')."""
    changed = 0
    for col in df.select_dtypes(include=["string", "object"]).columns:
        s = df[col]
        if s.nunique() > MAX_CATEGORIES:
            continue
        key = s.str.lower()
        canonical = s.groupby(key).agg(lambda x: x.value_counts().idxmax())
        fixed = key.map(canonical)
        changed += int((fixed.notna() & (fixed != s)).sum())
        df[col] = fixed
    return df, changed


def handle_missing(df: pd.DataFrame, fill_numeric: bool = True) -> tuple[pd.DataFrame, dict[str, int]]:
    """Drop mostly-empty rows, then fill: 'Unknown' for text, median for numbers (optional)."""
    stats = {"rows_dropped_mostly_empty": 0, "numeric_filled": 0, "text_filled": 0}
    keep = df.isna().mean(axis=1) <= MAX_MISSING_ROW_SHARE
    stats["rows_dropped_mostly_empty"] = int((~keep).sum())
    df = df[keep].copy()
    for col in df.columns:
        n = int(df[col].isna().sum())
        if not n:
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            if not fill_numeric:
                continue
            df[col] = df[col].fillna(df[col].median())
            stats["numeric_filled"] += n
        elif not pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].fillna("Unknown")
            stats["text_filled"] += n
    return df, stats


INTEGER_HINTS = ("quantity", "qty", "count")


def tidy_integers(df: pd.DataFrame) -> pd.DataFrame:
    """Store whole-number count columns as integers (2, not 2.0), keeping nulls."""
    for col in df.select_dtypes(include="number").columns:
        if any(h in col for h in INTEGER_HINTS) and (df[col].dropna() % 1 == 0).all():
            df[col] = df[col].astype("Int64")
    return df


def clean(df: pd.DataFrame, rules=None, fill_numeric: bool = True) -> tuple[pd.DataFrame, dict]:
    report: dict = {"rows_before": len(df)}
    df = standardise_columns(df)
    df, report["placeholders_to_null"] = normalise_text(df)
    report["missing_before"] = int(df.isna().sum().sum())  # blanks and placeholders now count as missing
    df, report["types_converted"], report["invalid_values_nulled"] = convert_types(df)
    df, report["category_spellings_unified"] = merge_inconsistent_categories(df)
    report["missing_after_parsing"] = int(df.isna().sum().sum())
    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_removed"] = before - len(df)
    if rules is not None:
        df, report["domain_rules"] = rules(df)
    df, report["missing_handling"] = handle_missing(df, fill_numeric)
    df = tidy_integers(df)
    report.update(rows_after=len(df), missing_after=int(df.isna().sum().sum()))
    return df.reset_index(drop=True), report


def write_report(report: dict, path: Path) -> None:
    lines = ["# Cleaning report", "", "| Step | Result |", "|---|---|"]
    for key, value in report.items():
        if isinstance(value, dict):
            lines += [f"| {key.replace('_', ' ')}: {k.replace('_', ' ')} | {v} |" for k, v in value.items()]
        else:
            lines.append(f"| {key.replace('_', ' ')} | {value} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean a raw CSV dataset.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rules", choices=["none", "cafe"], default="none", help="dataset-specific repair rules")
    parser.add_argument("--keep-numeric-nulls", action="store_true",
                        help="leave unrecoverable numeric gaps empty instead of filling with the median")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    try:
        raw = load(args.input)
    except (FileNotFoundError, pd.errors.ParserError) as err:
        raise SystemExit(f"Could not read {args.input}: {err}")

    rules = None
    if args.rules == "cafe":
        from cafe_rules import apply as rules
    cleaned, report = clean(raw, rules=rules, fill_numeric=not args.keep_numeric_nulls)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)
    write_report(report, args.output.with_name("cleaning_report.md"))
    log.info("Cleaned %d -> %d rows. Saved to %s", report["rows_before"], report["rows_after"], args.output)


if __name__ == "__main__":
    main()
