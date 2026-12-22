"""
Management command: import the retail sales CSV into the database.

Usage (from the project root, inside the virtual environment):
    python manage.py import_sales_data
    python manage.py import_sales_data --csv dataset/retail_sales_dataset.csv

What it does:
    1. Loads and validates the CSV (analytics/services/data_loader.py)
    2. Cleans and preprocesses it   (analytics/services/data_cleaner.py)
    3. Replaces the SalesTransaction table contents in one transaction
    4. Writes a DatasetImportLog audit record
    5. Clears the analytics cache so the dashboard reflects the new data
"""
from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from analytics.models import DatasetImportLog, SalesTransaction
from analytics.services.data_cleaner import clean_dataframe
from analytics.services.data_loader import load_csv
from analytics.services.data_service import clear_cache
from config.settings import DEFAULT_DATASET_CSV, UPLOAD_DIR


class Command(BaseCommand):
    help = "Validate, clean and load the retail sales CSV into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--csv", type=str, default=None,
            help="Path to the CSV file (defaults to dataset/retail_sales_dataset.csv)",
        )

    def handle(self, *args, **options):
        csv_path = options["csv"] or DEFAULT_DATASET_CSV
        self.stdout.write(f"Loading dataset: {csv_path}")

        # 1. Load + validate
        df_raw, report = load_csv(csv_path)
        self._print_report(report)

        if not report["is_valid"]:
            raise CommandError("Dataset failed validation. Nothing was imported.")

        # 2. Clean + preprocess
        df, cleaning = clean_dataframe(df_raw)
        for action in cleaning["actions"]:
            self.stdout.write(f"  - {action}")
        self.stdout.write(
            f"Cleaned dataset: {cleaning['rows_after']} rows "
            f"(removed {cleaning['rows_removed']}, missing values after cleaning: "
            f"{cleaning['missing_values_after']})"
        )

        # 3. Replace table contents atomically
        rows = [
            SalesTransaction(
                transaction_id=int(r["Transaction ID"]),
                date=r["Date"].date(),
                customer_id=str(r["Customer ID"]),
                gender=str(r["Gender"]),
                age=int(r["Age"]),
                product_category=str(r["Product Category"]),
                quantity=int(r["Quantity"]),
                price_per_unit=int(r["Price per Unit"]),
                total_amount=int(r["Total Amount"]),
            )
            for _, r in df.iterrows()
        ]
        with transaction.atomic():
            deleted = SalesTransaction.objects.all().delete()[0]
            SalesTransaction.objects.bulk_create(rows, batch_size=500)

        DatasetImportLog.objects.create(
            file_name=str(csv_path),
            rows_read=report["rows_read"],
            rows_loaded=len(rows),
            rows_rejected=cleaning["rows_removed"],
            is_valid=True,
            validation_report=report,
            cleaning_report=cleaning,
        )

        # 4. Refresh cached aggregates
        clear_cache()

        self.stdout.write(self.style.SUCCESS(
            f"Import complete: {len(rows)} transactions loaded "
            f"({deleted} old rows replaced). Dashboard cache cleared."
        ))

    def _print_report(self, report: dict):
        self.stdout.write("Validation report:")
        for key, value in report["checks"].items():
            self.stdout.write(f"  - {key}: {value}")
        for warning in report["warnings"]:
            self.stdout.write(self.style.WARNING(f"  WARNING: {warning}"))
        for error in report["errors"]:
            self.stdout.write(self.style.ERROR(f"  ERROR: {error}"))
        if "date_range" in report:
            self.stdout.write(f"  - date range: {report['date_range']}")
