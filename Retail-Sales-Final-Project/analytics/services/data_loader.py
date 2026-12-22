"""
Step 1 of the data pipeline: DATA LOADING & VALIDATION.

Reads the raw CSV file with pandas and produces a machine-readable
validation report. Nothing is "fixed" here - this module only reports
what it found so the UI can display a transparent data-quality panel.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = [
    "Transaction ID", "Date", "Customer ID", "Gender", "Age",
    "Product Category", "Quantity", "Price per Unit", "Total Amount",
]
EXPECTED_CATEGORIES = {"Beauty", "Clothing", "Electronics"}
EXPECTED_GENDERS = {"Male", "Female"}


def load_csv(path) -> tuple[pd.DataFrame, dict]:
    """Load a retail sales CSV and validate its structure and content.

    Returns:
        (df, report): the raw DataFrame and a validation report dict.
    """
    report: dict = {"file": str(path), "checks": {}, "errors": [], "warnings": []}

    df = pd.read_csv(path)
    report["rows_read"] = int(len(df))

    # -- structural checks -------------------------------------------------
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        report["errors"].append(f"Missing required columns: {missing_cols}")
        return df, report
    report["checks"]["required_columns_present"] = True

    extra = [c for c in df.columns if c not in REQUIRED_COLUMNS]
    if extra:
        report["warnings"].append(f"Extra columns ignored: {extra}")

    # -- content checks ----------------------------------------------------
    report["checks"]["missing_values_total"] = int(df[REQUIRED_COLUMNS].isna().sum().sum())
    report["checks"]["missing_values_by_column"] = {
        k: int(v) for k, v in df[REQUIRED_COLUMNS].isna().sum().items() if v > 0
    }
    report["checks"]["duplicate_rows"] = int(df.duplicated(subset=["Transaction ID"]).sum())

    dates = pd.to_datetime(df["Date"], errors="coerce")
    invalid_dates = int(dates.isna().sum())
    report["checks"]["invalid_dates"] = invalid_dates

    numeric_cols = ["Age", "Quantity", "Price per Unit", "Total Amount"]
    for col in numeric_cols:
        bad = int(pd.to_numeric(df[col], errors="coerce").isna().sum())
        if bad:
            report["errors"].append(f"Non-numeric values found in '{col}': {bad}")

    if invalid_dates:
        report["errors"].append(f"{invalid_dates} rows have invalid dates")

    if report["checks"]["duplicate_rows"]:
        report["warnings"].append(
            f"{report['checks']['duplicate_rows']} duplicate Transaction IDs found"
        )

    unknown_cat = set(df["Product Category"].dropna().unique()) - EXPECTED_CATEGORIES
    if unknown_cat:
        report["warnings"].append(f"Unexpected product categories: {sorted(unknown_cat)}")

    unknown_gen = set(df["Gender"].dropna().unique()) - EXPECTED_GENDERS
    if unknown_gen:
        report["warnings"].append(f"Unexpected gender values: {sorted(unknown_gen)}")

    negatives = int((df[["Quantity", "Price per Unit", "Total Amount"]] < 0).any(axis=1).sum())
    report["checks"]["negative_amount_rows"] = negatives
    if negatives:
        report["errors"].append(f"{negatives} rows contain negative quantities/amounts")

    # Cross-check business rule: Total Amount == Quantity x Price per Unit
    computed = df["Quantity"] * df["Price per Unit"]
    mismatches = int((computed != df["Total Amount"]).sum())
    report["checks"]["total_amount_mismatches"] = mismatches
    if mismatches:
        report["warnings"].append(
            f"{mismatches} rows where Total Amount != Quantity x Price per Unit"
        )

    # -- summary -----------------------------------------------------------
    if dates.notna().any():
        dmin, dmax = dates.min(), dates.max()
        report["date_range"] = {
            "min": str(dmin.date()) if pd.notna(dmin) else None,
            "max": str(dmax.date()) if pd.notna(dmax) else None,
            "months_covered": int(len(dates.dt.to_period("M").dropna().unique())),
        }

    report["is_valid"] = not report["errors"] and len(df) > 0
    return df, report
