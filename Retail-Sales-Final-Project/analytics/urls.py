"""
App-level URL configuration.

Page routes (HTML)                    API routes (JSON)
-----------------------------         ---------------------------------------
/                 dashboard           /api/kpi/
/sales/           sales trends        /api/dashboard/
/customers/       demographics        /api/monthly-sales/
/products/        categories          /api/quarterly-sales/
/insights/        EDA + insights      /api/category-performance/
/data-explorer/   data table          /api/demographics/
/data-pipeline/   data flow           /api/correlation/
                                      /api/statistics/
                                      /api/insights/
                                      /api/transactions/
                                      /api/export/csv/
                                      /api/meta/
                                      /api/data-quality/
"""
from django.urls import path

from . import api_views, views

urlpatterns = [
    # ---------------- Pages ----------------
    path("", views.dashboard, name="dashboard"),
    path("sales/", views.sales_analysis, name="sales_analysis"),
    path("customers/", views.customers, name="customers"),
    path("products/", views.products, name="products"),
    path("insights/", views.insights, name="insights"),
    path("data-explorer/", views.data_explorer, name="data_explorer"),
    path("data-pipeline/", views.data_pipeline, name="data_pipeline"),

    # ---------------- APIs ----------------
    path("api/kpi/", api_views.api_kpi, name="api_kpi"),
    path("api/dashboard/", api_views.api_dashboard, name="api_dashboard"),
    path("api/monthly-sales/", api_views.api_monthly_sales, name="api_monthly_sales"),
    path("api/quarterly-sales/", api_views.api_quarterly_sales, name="api_quarterly_sales"),
    path("api/category-performance/", api_views.api_category_performance, name="api_category_performance"),
    path("api/demographics/", api_views.api_demographics, name="api_demographics"),
    path("api/correlation/", api_views.api_correlation, name="api_correlation"),
    path("api/statistics/", api_views.api_statistics, name="api_statistics"),
    path("api/insights/", api_views.api_insights, name="api_insights"),
    path("api/transactions/", api_views.api_transactions, name="api_transactions"),
    path("api/export/csv/", api_views.api_export_csv, name="api_export_csv"),
    path("api/meta/", api_views.api_meta, name="api_meta"),
    path("api/data-quality/", api_views.api_data_quality, name="api_data_quality"),
]
