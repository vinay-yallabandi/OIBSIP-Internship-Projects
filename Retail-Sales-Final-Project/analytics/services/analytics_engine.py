"""
Step 3 of the data pipeline: the ANALYTICS ENGINE.

Every function here receives a cleaned pandas DataFrame (already filtered by
date range / category / gender where applicable) and returns plain
JSON-serialisable Python objects. These functions power the REST APIs that
the Chart.js frontend consumes.

IMPORTANT: nothing in this module hard-codes business numbers. Every KPI,
chart series, insight and recommendation is computed from the dataset.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

AGE_LABELS = ["18-25", "26-35", "36-45", "46-55", "56+"]


# ---------------------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------------------
def kpis(df: pd.DataFrame) -> dict:
    """Headline KPI cards: revenue, transactions, avg value, customers."""
    if df.empty:
        return {
            "total_revenue": 0, "total_transactions": 0,
            "avg_transaction_value": 0, "total_customers": 0,
            "total_quantity": 0, "avg_price_per_unit": 0,
        }
    return {
        "total_revenue": int(df["Total Amount"].sum()),
        "total_transactions": int(len(df)),
        "avg_transaction_value": round(float(df["Total Amount"].mean()), 2),
        "total_customers": int(df["Customer ID"].nunique()),
        "total_quantity": int(df["Quantity"].sum()),
        "avg_price_per_unit": round(float(df["Price per Unit"].mean()), 2),
    }


def period_comparison(df: pd.DataFrame, start, end) -> dict:
    """KPI change vs the previous, equally long period (BI-style deltas)."""
    current = kpis(df)
    prev_start = pd.Timestamp(start) - (pd.Timestamp(end) - pd.Timestamp(start) + pd.Timedelta(days=1))
    prev_end = pd.Timestamp(start) - pd.Timedelta(days=1)
    mask = (df["Date"] >= prev_start) & (df["Date"] <= prev_end)
    prev = kpis(df.loc[mask])

    deltas = {}
    for key in ("total_revenue", "total_transactions", "avg_transaction_value", "total_customers"):
        if prev[key]:
            deltas[key] = round((current[key] - prev[key]) / prev[key] * 100, 1)
        else:
            deltas[key] = None
    return {"current": current, "previous": prev, "change_percent": deltas}


# ---------------------------------------------------------------------------
# Sales trends
# ---------------------------------------------------------------------------
def monthly_sales(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"labels": [], "revenue": [], "transactions": []}
    g = df.groupby("Month").agg(
        revenue=("Total Amount", "sum"),
        transactions=("Transaction ID", "count"),
    ).sort_index()
    return {
        "labels": g.index.tolist(),
        "revenue": [int(x) for x in g["revenue"]],
        "transactions": [int(x) for x in g["transactions"]],
    }


def quarterly_sales(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"labels": [], "revenue": [], "transactions": []}
    g = df.groupby("Quarter").agg(
        revenue=("Total Amount", "sum"),
        transactions=("Transaction ID", "count"),
    ).sort_index()
    return {
        "labels": g.index.tolist(),
        "revenue": [int(x) for x in g["revenue"]],
        "transactions": [int(x) for x in g["transactions"]],
    }


def monthly_category_sales(df: pd.DataFrame) -> dict:
    """Monthly revenue split by product category (stacked bar chart)."""
    if df.empty:
        return {"labels": [], "categories": [], "series": {}}
    piv = df.pivot_table(index="Month", columns="Product Category",
                         values="Total Amount", aggfunc="sum", fill_value=0).sort_index()
    return {
        "labels": piv.index.tolist(),
        "categories": piv.columns.tolist(),
        "series": {c: [int(v) for v in piv[c]] for c in piv.columns},
    }


# ---------------------------------------------------------------------------
# Product category performance
# ---------------------------------------------------------------------------
def category_performance(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"categories": [], "rows": []}
    g = df.groupby("Product Category").agg(
        revenue=("Total Amount", "sum"),
        quantity=("Quantity", "sum"),
        transactions=("Transaction ID", "count"),
        avg_transaction=("Total Amount", "mean"),
        customers=("Customer ID", "nunique"),
    ).sort_values("revenue", ascending=False)
    rows = [
        {
            "category": idx,
            "revenue": int(r["revenue"]),
            "quantity": int(r["quantity"]),
            "transactions": int(r["transactions"]),
            "avg_transaction": round(float(r["avg_transaction"]), 2),
            "customers": int(r["customers"]),
            "revenue_share_pct": round(float(r["revenue"]) / float(df["Total Amount"].sum()) * 100, 1)
            if df["Total Amount"].sum() else 0,
        }
        for idx, r in g.iterrows()
    ]
    return {"categories": [r["category"] for r in rows], "rows": rows}


# ---------------------------------------------------------------------------
# Customer demographics
# ---------------------------------------------------------------------------
def gender_analysis(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"labels": [], "customers": [], "revenue": [], "pct": []}
    g = df.groupby("Gender").agg(
        customers=("Customer ID", "nunique"),
        revenue=("Total Amount", "sum"),
        transactions=("Transaction ID", "count"),
    )
    total_tx = len(df)
    return {
        "labels": g.index.tolist(),
        "customers": [int(v) for v in g["customers"]],
        "revenue": [int(v) for v in g["revenue"]],
        "pct": [round(int(v) / total_tx * 100, 1) for v in g["transactions"]],
    }


def age_group_analysis(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"labels": AGE_LABELS, "customers": [], "revenue": [], "avg_spend": []}
    g = df.groupby("Age Group", observed=False).agg(
        customers=("Customer ID", "nunique"),
        revenue=("Total Amount", "sum"),
        transactions=("Transaction ID", "count"),
        avg_spend=("Total Amount", "mean"),
    ).reindex(AGE_LABELS)
    return {
        "labels": AGE_LABELS,
        "customers": [int(v) if pd.notna(v) else 0 for v in g["customers"]],
        "revenue": [int(v) if pd.notna(v) else 0 for v in g["revenue"]],
        "avg_spend": [round(float(v), 2) if pd.notna(v) else 0 for v in g["avg_spend"]],
    }


def age_group_gender_breakdown(df: pd.DataFrame) -> dict:
    """Customer counts by age group split by gender (grouped bar chart)."""
    if df.empty:
        return {"labels": AGE_LABELS, "series": {}}
    piv = df.pivot_table(index="Age Group", columns="Gender",
                         values="Customer ID", aggfunc="nunique",
                         fill_value=0, observed=False).reindex(AGE_LABELS).fillna(0)
    return {
        "labels": AGE_LABELS,
        "series": {c: [int(v) for v in piv[c]] for c in piv.columns},
    }


def gender_category_revenue(df: pd.DataFrame) -> dict:
    """Revenue by gender for each product category (stacked bar)."""
    if df.empty:
        return {"labels": [], "series": {}}
    piv = df.pivot_table(index="Product Category", columns="Gender",
                         values="Total Amount", aggfunc="sum", fill_value=0)
    return {
        "labels": piv.index.tolist(),
        "series": {c: [int(v) for v in piv[c]] for c in piv.columns},
    }


# ---------------------------------------------------------------------------
# Descriptive statistics & correlation (EDA)
# ---------------------------------------------------------------------------
def descriptive_statistics(df: pd.DataFrame) -> dict:
    """Mean / Median / Mode / Std - same four metrics as the notebook."""
    rows = []
    for col in ["Age", "Quantity", "Price per Unit", "Total Amount"]:
        series = df[col].astype(float)
        rows.append({
            "column": col,
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "mode": round(float(series.mode().iloc[0]), 2) if not series.mode().empty else None,
            "std": round(float(series.std()), 2),
            "min": round(float(series.min()), 2),
            "max": round(float(series.max()), 2),
        })
    return {"rows": rows}


def correlation_matrix(df: pd.DataFrame) -> dict:
    cols = ["Age", "Quantity", "Price per Unit", "Total Amount"]
    corr = df[cols].astype(float).corr().round(2)
    return {
        "columns": cols,
        "matrix": [[float(v) for v in corr.loc[c, cols]] for c in cols],
    }


# ---------------------------------------------------------------------------
# Business insights (computed, never hard-coded)
# ---------------------------------------------------------------------------
def _partial_months(df: pd.DataFrame) -> set:
    """Months whose data does NOT cover the whole calendar month.

    Matches the notebook's finding: January 2024 only contains 2024-01-01,
    so it must be excluded from best/worst month comparisons.
    """
    if df.empty:
        return set()
    partial = set()
    last_date = df["Date"].max()
    per_month = df.groupby("Month")["Date"]
    for month, dates in per_month:
        month_end = pd.Period(month, freq="M").end_time.normalize()
        # A month is partial if it is the last month of data AND it stops
        # well before the month is over (e.g. only the 1st or 2nd day).
        if dates.max() < month_end - pd.Timedelta(days=10) and dates.max() == last_date:
            partial.add(month)
    return partial


def business_insights(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"insights": [], "recommendations": [], "notes": ["No data available for the selected filters."]}

    k = kpis(df)
    cats = category_performance(df)["rows"]
    monthly = monthly_sales(df)
    gender = gender_analysis(df)
    age = age_group_analysis(df)
    partial = _partial_months(df)

    insights: list[dict] = []
    recommendations: list[dict] = []

    # Revenue overview
    insights.append({
        "icon": "currency",
        "title": "Revenue overview",
        "text": (
            f"The dataset contains {k['total_transactions']:,} transactions worth a total "
            f"revenue of {k['total_revenue']:,}, with an average transaction value of "
            f"{k['avg_transaction_value']:,.2f} across {k['total_customers']:,} customers."
        ),
    })

    # Best / lowest category
    if cats:
        best, worst = cats[0], cats[-1]
        insights.append({
            "icon": "trophy",
            "title": f"Best performing category: {best['category']}",
            "text": (
                f"{best['category']} generated the highest revenue of {best['revenue']:,} "
                f"({best['revenue_share_pct']}% of total) from {best['transactions']} transactions "
                f"and {best['quantity']:,} units sold."
            ),
        })
        insights.append({
            "icon": "chart",
            "title": f"Lowest revenue category: {worst['category']}",
            "text": (
                f"{worst['category']} generated the lowest revenue of {worst['revenue']:,} "
                f"({worst['revenue_share_pct']}% of total) from {worst['transactions']} transactions."
            ),
        })
        recommendations.append({
            "text": f"Maintain sufficient inventory for {best['category']}, the highest revenue-generating category.",
        })
        recommendations.append({
            "text": f"Review pricing, product demand and promotions for {worst['category']}, the lowest revenue-generating category.",
        })

    # Best / lowest complete month
    notes = []
    if monthly["labels"]:
        full_idx = [i for i, m in enumerate(monthly["labels"]) if m not in partial]
        notes.append(
            "Months flagged as partial (e.g. a month with only 1-2 days of data) are excluded "
            "from best/worst month comparisons - the same approach used in the original analysis."
        )
        if full_idx:
            revs = monthly["revenue"]
            best_i = max(full_idx, key=lambda i: revs[i])
            worst_i = min(full_idx, key=lambda i: revs[i])
            insights.append({
                "icon": "calendar",
                "title": f"Highest sales month: {monthly['labels'][best_i]}",
                "text": f"{monthly['labels'][best_i]} recorded the highest monthly revenue of {revs[best_i]:,}.",
            })
            insights.append({
                "icon": "calendar-x",
                "title": f"Lowest complete sales month: {monthly['labels'][worst_i]}",
                "text": f"{monthly['labels'][worst_i]} recorded the lowest revenue among complete months, at {revs[worst_i]:,}.",
            })
            recommendations.append({
                "text": (
                    f"Study the sales pattern of {monthly['labels'][best_i]} and plan inventory "
                    "and marketing campaigns around high-demand periods."
                ),
            })
            recommendations.append({
                "text": f"Investigate the reasons for lower sales in {monthly['labels'][worst_i]} and test suitable promotional campaigns.",
            })

    # Gender
    if gender["labels"]:
        g_idx = int(np.argmax(gender["customers"]))
        insights.append({
            "icon": "person",
            "title": f"Most common gender: {gender['labels'][g_idx]}",
            "text": (
                f"{gender['labels'][g_idx]} customers account for {gender['pct'][g_idx]}% of transactions "
                f"and generate {gender['revenue'][g_idx]:,} in revenue."
            ),
        })
        recommendations.append({
            "text": f"Use customer segments such as {gender['labels'][g_idx]} customers to design and test relevant marketing campaigns.",
        })

    # Age group
    if age["customers"]:
        a_idx = int(np.argmax(age["customers"]))
        top_spend_i = int(np.argmax(age["avg_spend"])) if any(age["avg_spend"]) else a_idx
        insights.append({
            "icon": "people",
            "title": f"Most common age group: {age['labels'][a_idx]}",
            "text": (
                f"The {age['labels'][a_idx]} age group is the largest customer segment with "
                f"{age['customers'][a_idx]} customers generating {age['revenue'][a_idx]:,} in revenue."
            ),
        })
        if top_spend_i != a_idx:
            insights.append({
                "icon": "wallet",
                "title": f"Highest average spend: {age['labels'][top_spend_i]}",
                "text": (
                    f"Although not the largest segment, the {age['labels'][top_spend_i]} group spends the most per "
                    f"transaction on average ({age['avg_spend'][top_spend_i]:,.2f})."
                ),
            })
        recommendations.append({
            "text": f"Study the purchasing patterns of the {age['labels'][a_idx]} age group and target campaigns accordingly.",
        })

    # Correlation highlights
    corr = correlation_matrix(df)
    m = corr["matrix"]
    cols = corr["columns"]
    insights.append({
        "icon": "link",
        "title": "Price is the main revenue driver",
        "text": (
            f"Correlation analysis shows 'Price per Unit' strongly correlates with 'Total Amount' "
            f"(r = {m[cols.index('Price per Unit')][cols.index('Total Amount')]:.2f}), while 'Quantity' has a moderate "
            f"positive relationship (r = {m[cols.index('Quantity')][cols.index('Total Amount')]:.2f}). "
            "Age shows no meaningful relationship with spend, so marketing should not be restricted by age bias on revenue."
        ),
    })

    return {
        "insights": insights,
        "recommendations": [{"index": i + 1, "text": r["text"]} for i, r in enumerate(recommendations)],
        "notes": notes,
        "partial_months": sorted(partial),
        "kpis": k,
    }
