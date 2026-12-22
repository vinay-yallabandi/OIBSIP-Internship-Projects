"""
Page views (the HTML "frontend" side of Django).

Each view renders one dashboard page. The pages themselves contain almost no
data - they load everything dynamically from the JSON APIs (api_views.py)
using JavaScript + Chart.js. This is the classic separation:

    views.py      -> returns HTML (templates)
    api_views.py  -> returns JSON (consumed by the frontend JavaScript)
"""
from django.shortcuts import render
from django.utils import timezone

from .models import DatasetImportLog, SalesTransaction


def dashboard(request):
    """Overview page: KPI cards + monthly/quarterly/category/demographic charts."""
    context = {
        "active_page": "dashboard",
        "total_rows": SalesTransaction.objects.count(),
        "generated_on": timezone.localtime(),
    }
    return render(request, "analytics/dashboard.html", context)


def sales_analysis(request):
    """Sales trends page: monthly, quarterly and category-dimension sales."""
    context = {"active_page": "sales", "total_rows": SalesTransaction.objects.count()}
    return render(request, "analytics/sales.html", context)


def customers(request):
    """Customer demographics page: gender and age-group analysis."""
    context = {"active_page": "customers", "total_rows": SalesTransaction.objects.count()}
    return render(request, "analytics/customers.html", context)


def products(request):
    """Product category performance page."""
    context = {"active_page": "products", "total_rows": SalesTransaction.objects.count()}
    return render(request, "analytics/products.html", context)


def insights(request):
    """EDA page: descriptive statistics, correlation heatmap, insights and recommendations."""
    context = {"active_page": "insights", "total_rows": SalesTransaction.objects.count()}
    return render(request, "analytics/insights.html", context)


def data_explorer(request):
    """Interactive data table page: search, sorting, filtering, pagination, CSV export."""
    context = {
        "active_page": "data_explorer",
        "total_rows": SalesTransaction.objects.count(),
    }
    return render(request, "analytics/data_explorer.html", context)


def data_pipeline(request):
    """Explains the complete CSV -> SQLite -> pandas -> API -> Chart.js data flow
    and shows the current data-quality / validation status."""
    from .services.data_loader import load_csv
    from config.settings import DEFAULT_DATASET_CSV

    _, report = load_csv(DEFAULT_DATASET_CSV)
    latest_import = DatasetImportLog.objects.first()

    context = {
        "active_page": "pipeline",
        "total_rows": SalesTransaction.objects.count(),
        "validation": report,
        "latest_import": latest_import,
    }
    return render(request, "analytics/data_pipeline.html", context)
