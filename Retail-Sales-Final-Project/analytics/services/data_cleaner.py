"""
Step 2 of the data pipeline: DATA CLEANING & PREPROCESSING.

Mirrors the logic of the original notebook script `02_data_cleaning.py`:
  - drop fully-empty rows,
  - parse dates properly,
  - remove duplicate transactions,
  - enforce correct dtypes,
  - derive helper columns (Month, Quarter, Age Group) used by the analytics.
"""
from __future__ import annotations

import pandas as pd

AGE_BINS = [17, 25, 35, 45, 55, 120]
AGE_LABELS = ["18-25", "26-35", "36-45", "46-55", "56+"]


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean the raw dataset and return (clean_df, cleaning_report)."""
    report: dict = {"rows_before": int(len(df)), "actions": []}

    df = df.copy()

    # 1. Drop rows that are completely empty
    empty = int(df.isna().all(axis=1).sum())
    if empty:
        df = df.dropna(how="all")
        report["actions"].append(f"Dropped {empty} completely empty rows")

    # 2. Parse dates; drop rows with unparseable dates
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    bad_dates = int(df["Date"].isna().sum())
    if bad_dates:
        df = df.dropna(subset=["Date"])
        report["actions"].append(f"Dropped {bad_dates} rows with invalid dates")

    # 3. Remove duplicate transaction IDs (keep the first occurrence)
    dupes = int(df.duplicated(subset=["Transaction ID"]).sum())
    if dupes:
        df = df.drop_duplicates(subset=["Transaction ID"], keep="first")
        report["actions"].append(f"Removed {dupes} duplicate transactions")

    # 4. Trim whitespace on text columns
    for col in ["Customer ID", "Gender", "Product Category"]:
        df[col] = df[col].astype(str).str.strip()

    # 5. Enforce integer dtypes
    for col in ["Transaction ID", "Age", "Quantity", "Price per Unit", "Total Amount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    # 6. Derived columns used across the analytics engine
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)
    df["Age Group"] = pd.cut(df["Age"], bins=AGE_BINS, labels=AGE_LABELS, right=True)

    report["rows_after"] = int(len(df))
    report["rows_removed"] = report["rows_before"] - report["rows_after"]
    report["missing_values_after"] = int(
        df[["Transaction ID", "Date", "Customer ID", "Gender", "Age",
            "Product Category", "Quantity", "Price per Unit", "Total Amount"]]
        .isna().sum().sum()
    )
    return df, report
