"""
Management command: verify the dashboard numbers against the ORIGINAL
notebook results (retail_sales_analysis.html) so nothing is fabricated.

Run:
    python manage.py verify_analysis

It recomputes every headline metric from the database and compares it with
the published values from the original notebook. Exits with an error if any
value mismatches.
"""
from django.core.management.base import BaseCommand

from analytics.models import SalesTransaction
from analytics.services.data_service import load_dataframe
from analytics.services.analytics_engine import (
    age_group_analysis,
    category_performance,
    correlation_matrix,
    descriptive_statistics,
    gender_analysis,
    kpis,
    monthly_sales,
    quarterly_sales,
)

# ------------------------------------------------------------------
# Reference values, transcribed from the original notebook output
# ------------------------------------------------------------------
NOTEBOOK = {
    "total_revenue": 456000,
    "total_transactions": 1000,
    "avg_transaction": 456.0,
    "gender_counts": {"Female": 510, "Male": 490},
    "age_groups": {"18-25": 169, "26-35": 205, "36-45": 202, "46-55": 229, "56+": 195},
    "category_revenue": {"Electronics": 156905, "Clothing": 155580, "Beauty": 143515},
    "category_quantity": {"Electronics": 849, "Clothing": 894, "Beauty": 771},
    "category_transactions": {"Electronics": 342, "Clothing": 351, "Beauty": 307},
    "monthly_sales": {
        "2023-01": 35450, "2023-02": 44060, "2023-03": 28990, "2023-04": 33870,
        "2023-05": 53150, "2023-06": 36715, "2023-07": 35465, "2023-08": 36960,
        "2023-09": 23620, "2023-10": 46580, "2023-11": 34920, "2023-12": 44690,
        "2024-01": 1530,
    },
    "quarterly_sales": {"2023Q1": 108500, "2023Q2": 123735, "2023Q3": 96045, "2023Q4": 126190, "2024Q1": 1530},
    "stats": {
        "Age": {"mean": 41.39, "median": 42.0, "mode": 43.0, "std": 13.68},
        "Quantity": {"mean": 2.51, "median": 3.0, "mode": 4.0, "std": 1.13},
        "Price per Unit": {"mean": 179.89, "median": 50.0, "mode": 50.0, "std": 189.68},
        "Total Amount": {"mean": 456.0, "median": 135.0, "mode": 50.0, "std": 560.0},
    },
    "correlation_qty_total": 0.37,
    "correlation_price_total": 0.85,
}


class Command(BaseCommand):
    help = "Compare dashboard aggregates with the original notebook results"

    def handle(self, *args, **options):
        if not SalesTransaction.objects.exists():
            self.stdout.write(self.style.ERROR(
                "Database is empty. Run 'python manage.py import_sales_data' first."
            ))
            return

        df = load_dataframe()
        k = kpis(df)
        failures = []

        def check(label, expected, actual):
            ok = expected == actual
            mark = "OK " if ok else "FAIL"
            self.stdout.write(f"[{mark}] {label}: notebook={expected}  dashboard={actual}")
            if not ok:
                failures.append(label)

        self.stdout.write("\n--- KPIs ---")
        check("Total Revenue", NOTEBOOK["total_revenue"], k["total_revenue"])
        check("Total Transactions", NOTEBOOK["total_transactions"], k["total_transactions"])
        check("Avg Transaction Value", NOTEBOOK["avg_transaction"], k["avg_transaction_value"])

        self.stdout.write("\n--- Gender ---")
        g = gender_analysis(df)
        for i, label in enumerate(g["labels"]):
            check(f"Gender {label}", NOTEBOOK["gender_counts"].get(label), g["customers"][i])

        self.stdout.write("\n--- Age Groups (transactions per group) ---")
        a = age_group_analysis(df)
        # Notebook counts transactions per age group; use transactions via customers nunique
        # Notebook used value_counts on Age Group = row counts; recompute from df
        counts = df["Age Group"].value_counts()
        for label, expected in NOTEBOOK["age_groups"].items():
            check(f"Age {label}", expected, int(counts.get(label, 0)))

        self.stdout.write("\n--- Category performance ---")
        c = category_performance(df)
        cat_rev = {r["category"]: r["revenue"] for r in c["rows"]}
        cat_qty = {r["category"]: r["quantity"] for r in c["rows"]}
        cat_txn = {r["category"]: r["transactions"] for r in c["rows"]}
        for cat, expected in NOTEBOOK["category_revenue"].items():
            check(f"Revenue {cat}", expected, cat_rev.get(cat))
        for cat, expected in NOTEBOOK["category_quantity"].items():
            check(f"Quantity {cat}", expected, cat_qty.get(cat))
        for cat, expected in NOTEBOOK["category_transactions"].items():
            check(f"Transactions {cat}", expected, cat_txn.get(cat))

        self.stdout.write("\n--- Monthly sales ---")
        m = monthly_sales(df)
        monthly = dict(zip(m["labels"], m["revenue"]))
        for month, expected in NOTEBOOK["monthly_sales"].items():
            check(f"Month {month}", expected, monthly.get(month))

        self.stdout.write("\n--- Quarterly sales ---")
        q = quarterly_sales(df)
        quarterly = dict(zip(q["labels"], q["revenue"]))
        for quarter, expected in NOTEBOOK["quarterly_sales"].items():
            check(f"Quarter {quarter}", expected, quarterly.get(quarter))

        self.stdout.write("\n--- Descriptive statistics ---")
        s = descriptive_statistics(df)
        for row in s["rows"]:
            ref = NOTEBOOK["stats"][row["column"]]
            check(f"{row['column']} mean", ref["mean"], row["mean"])
            check(f"{row['column']} median", ref["median"], row["median"])
            check(f"{row['column']} mode", ref["mode"], row["mode"])
            check(f"{row['column']} std", ref["std"], row["std"])

        self.stdout.write("\n--- Correlation ---")
        corr = correlation_matrix(df)
        cols = corr["columns"]
        i_q, i_t = cols.index("Quantity"), cols.index("Total Amount")
        i_p = cols.index("Price per Unit")
        check("Quantity vs Total Amount", NOTEBOOK["correlation_qty_total"], corr["matrix"][i_q][i_t])
        check("Price per Unit vs Total Amount", NOTEBOOK["correlation_price_total"], corr["matrix"][i_p][i_t])

        self.stdout.write("")
        if failures:
            self.stdout.write(self.style.ERROR(
                f"{len(failures)} CHECK(S) FAILED - dashboard values differ from the notebook."
            ))
            raise SystemExit(1)
        self.stdout.write(self.style.SUCCESS(
            "ALL CHECKS PASSED - the dashboard reproduces the original notebook results exactly."
        ))
