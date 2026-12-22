from django.contrib import admin

from .models import DatasetImportLog, SalesTransaction


@admin.register(SalesTransaction)
class SalesTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "transaction_id", "date", "customer_id", "gender", "age",
        "product_category", "quantity", "price_per_unit", "total_amount",
    )
    list_filter = ("product_category", "gender", "date")
    search_fields = ("customer_id", "transaction_id")
    date_hierarchy = "date"


@admin.register(DatasetImportLog)
class DatasetImportLogAdmin(admin.ModelAdmin):
    list_display = ("file_name", "imported_at", "rows_read", "rows_loaded", "rows_rejected", "is_valid")
    readonly_fields = ("file_name", "imported_at", "rows_read", "rows_loaded",
                       "rows_rejected", "is_valid", "validation_report", "cleaning_report")
