"""
Database models.

The single table `SalesTransaction` stores one retail sales record per row -
exactly the same columns as the original CSV dataset:

    Transaction ID | Date | Customer ID | Gender | Age |
    Product Category | Quantity | Price per Unit | Total Amount

Data flow:  dataset CSV  ->  import_sales_data command  ->  this table  ->
            analytics services (pandas)  ->  JSON APIs  ->  Chart.js frontend
"""
from django.db import models


class SalesTransaction(models.Model):
    """One retail sales transaction (one row of the source dataset)."""

    transaction_id = models.IntegerField(unique=True, db_index=True)
    date = models.DateField(db_index=True)
    customer_id = models.CharField(max_length=20, db_index=True)
    gender = models.CharField(max_length=10, db_index=True)
    age = models.IntegerField()
    product_category = models.CharField(max_length=50, db_index=True)
    quantity = models.IntegerField()
    price_per_unit = models.IntegerField()
    total_amount = models.IntegerField()

    class Meta:
        verbose_name = "Sales Transaction"
        verbose_name_plural = "Sales Transactions"
        ordering = ["transaction_id"]
        indexes = [
            models.Index(fields=["date", "product_category"]),
            models.Index(fields=["gender", "age"]),
        ]

    def __str__(self):
        return f"#{self.transaction_id} - {self.customer_id} - {self.product_category} - {self.total_amount}"


class DatasetImportLog(models.Model):
    """Audit trail of every CSV import (used on the Data Pipeline page)."""

    file_name = models.CharField(max_length=255)
    imported_at = models.DateTimeField(auto_now_add=True)
    rows_read = models.IntegerField()
    rows_loaded = models.IntegerField()
    rows_rejected = models.IntegerField()
    is_valid = models.BooleanField()
    validation_report = models.JSONField(default=dict, blank=True)
    cleaning_report = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-imported_at"]
        verbose_name = "Dataset Import Log"
        verbose_name_plural = "Dataset Import Logs"

    def __str__(self):
        return f"{self.file_name} @ {self.imported_at:%Y-%m-%d %H:%M} ({self.rows_loaded} rows)"
