"""
Step 4 of the pipeline: DATA SERVICE (SQLite -> pandas -> JSON).

This is the bridge between the Django database and the analytics engine:

    1. Reads SalesTransaction rows from SQLite into a pandas DataFrame.
    2. Applies date-range / category / gender filters.
    3. Calls the analytics engine and caches the JSON result.

Because the dataset only changes when a new CSV is imported, results are
cached and the cache is cleared automatically after every import.
"""
from __future__ import annotations

import pandas as pd
from django.core.cache import cache

from analytics.models import SalesTransaction
from .analytics_engine import (
    age_group_analysis,
    age_group_gender_breakdown,
    business_insights,
    category_performance,
    correlation_matrix,
    descriptive_statistics,
    gender_analysis,
    gender_category_revenue,
    kpis,
    monthly_category_sales,
    monthly_sales,
    period_comparison,
    quarterly_sales,
)

CACHE_TIMEOUT = 600  # seconds


# ---------------------------------------------------------------------------
# DataFrame access
# ---------------------------------------------------------------------------
def load_dataframe() -> pd.DataFrame:
    """Load all transactions from the database into a cleaned DataFrame."""
    qs = SalesTransaction.objects.all().values(
        "transaction_id", "date", "customer_id", "gender", "age",
        "product_category", "quantity", "price_per_unit", "total_amount",
    )
    df = pd.DataFrame.from_records(qs)
    if df.empty:
        return df

    df = df.rename(columns={
        "transaction_id": "Transaction ID",
        "date": "Date",
        "customer_id": "Customer ID",
        "gender": "Gender",
        "age": "Age",
        "product_category": "Product Category",
        "quantity": "Quantity",
        "price_per_unit": "Price per Unit",
        "total_amount": "Total Amount",
    })
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.strftime("%Y-%m")
    df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)
    df["Age Group"] = pd.cut(
        df["Age"], bins=[17, 25, 35, 45, 55, 120],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"],
    )
    return df


def get_filtered_dataframe(start=None, end=None, category=None, gender=None) -> pd.DataFrame:
    cache_key = f"df:{start}:{end}:{category}:{gender}"
    df = cache.get(cache_key)
    if df is not None:
        return df

    df = load_dataframe()
    if not df.empty:
        if start:
            df = df[df["Date"] >= pd.Timestamp(start)]
        if end:
            df = df[df["Date"] <= pd.Timestamp(end)]
        if category and category != "all":
            df = df[df["Product Category"] == category]
        if gender and gender != "all":
            df = df[df["Gender"] == gender]
    cache.set(cache_key, df, CACHE_TIMEOUT)
    return df


def clear_cache() -> None:
    """Invalidate every cached aggregate (called after each import)."""
    cache.clear()


# ---------------------------------------------------------------------------
# High-level API payloads
# ---------------------------------------------------------------------------
def kpi_payload(start=None, end=None, with_comparison=False) -> dict:
    df = get_filtered_dataframe(start, end)
    if with_comparison and start and end:
        return period_comparison(df, start, end)
    return kpis(df)


def full_dashboard_payload(start=None, end=None, category=None, gender=None) -> dict:
    df = get_filtered_dataframe(start, end, category, gender)
    return {
        "kpis": kpis(df),
        "monthly": monthly_sales(df),
        "quarterly": quarterly_sales(df),
        "monthly_category": monthly_category_sales(df),
        "categories": category_performance(df),
        "gender": gender_analysis(df),
        "age_groups": age_group_analysis(df),
        "age_gender": age_group_gender_breakdown(df),
        "gender_category": gender_category_revenue(df),
        "statistics": descriptive_statistics(df),
        "correlation": correlation_matrix(df),
        "insights": business_insights(df),
    }
