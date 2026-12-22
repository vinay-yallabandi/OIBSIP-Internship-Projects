"""
REST-style JSON API views.

The frontend JavaScript (fetch + Chart.js) consumes these endpoints:
    /api/kpi/                    headline KPIs (+ optional period comparison)
    /api/dashboard/              everything a page needs in ONE request
    /api/monthly-sales/          monthly revenue & transactions
    /api/quarterly-sales/        quarterly revenue & transactions
    /api/category-performance/   product category table + series
    /api/demographics/           gender + age group analysis
    /api/correlation/            correlation matrix (heatmap)
    /api/statistics/             descriptive statistics (EDA)
    /api/insights/               business insights + recommendations
    /api/transactions/           paginated/searchable/sortable data table
    /api/export/csv/             downloadable CSV report (honours filters)
    /api/data-quality/           validation report of the source dataset
    /api/meta/                   filter options (categories, gender, date range)
"""
import csv
import datetime as dt
import json

from django.db.models import Max, Min, Q
from django.http import HttpResponse
from django.views.decorators.http import require_GET

from .models import SalesTransaction
from .services import data_loader
from .services.data_service import (
    full_dashboard_payload,
    get_filtered_dataframe,
    kpi_payload,
)
from .services.analytics_engine import (
    age_group_analysis,
    category_performance,
    correlation_matrix,
    descriptive_statistics,
    gender_analysis,
)
from config.settings import DEFAULT_DATASET_CSV


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _parse_date(value: str):
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _filters(request):
    """Extract the standard filter set shared by all analytics endpoints."""
    return {
        "start": _parse_date(request.GET.get("start")),
        "end": _parse_date(request.GET.get("end")),
        "category": request.GET.get("category", "all"),
        "gender": request.GET.get("gender", "all"),
    }


# ---------------------------------------------------------------------------
# Analytics endpoints
# ---------------------------------------------------------------------------
@require_GET
def api_kpi(request):
    f = _filters(request)
    with_comparison = request.GET.get("compare") == "1"
    return HttpResponse(
        _json(kpi_payload(f["start"], f["end"], with_comparison)),
        content_type="application/json",
    )


@require_GET
def api_dashboard(request):
    """One combined payload for the dashboard overview page."""
    f = _filters(request)
    payload = full_dashboard_payload(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json(payload), content_type="application/json")


@require_GET
def api_monthly_sales(request):
    f = _filters(request)
    from .services.analytics_engine import monthly_sales, monthly_category_sales
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json({
        "monthly": monthly_sales(df),
        "monthly_category": monthly_category_sales(df),
    }), content_type="application/json")


@require_GET
def api_quarterly_sales(request):
    f = _filters(request)
    from .services.analytics_engine import quarterly_sales
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json({"quarterly": quarterly_sales(df)}), content_type="application/json")


@require_GET
def api_category_performance(request):
    f = _filters(request)
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json(category_performance(df)), content_type="application/json")


@require_GET
def api_demographics(request):
    f = _filters(request)
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json({
        "gender": gender_analysis(df),
        "age_groups": age_group_analysis(df),
    }), content_type="application/json")


@require_GET
def api_correlation(request):
    f = _filters(request)
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json(correlation_matrix(df)), content_type="application/json")


@require_GET
def api_statistics(request):
    f = _filters(request)
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    return HttpResponse(_json(descriptive_statistics(df)), content_type="application/json")


@require_GET
def api_insights(request):
    f = _filters(request)
    df = get_filtered_dataframe(f["start"], f["end"], f["category"], f["gender"])
    from .services.analytics_engine import business_insights
    return HttpResponse(_json(business_insights(df)), content_type="application/json")


# ---------------------------------------------------------------------------
# Data table endpoint (server-side processing)
# ---------------------------------------------------------------------------
SORTABLE_FIELDS = {
    "transaction_id": "transaction_id",
    "date": "date",
    "customer_id": "customer_id",
    "gender": "gender",
    "age": "age",
    "product_category": "product_category",
    "quantity": "quantity",
    "price_per_unit": "price_per_unit",
    "total_amount": "total_amount",
}


@require_GET
def api_transactions(request):
    """Server-side search / filter / sort / paginate for the data explorer."""
    qs = SalesTransaction.objects.all()

    search = request.GET.get("search", "").strip()
    if search:
        qs = qs.filter(
            Q(customer_id__icontains=search)
            | Q(gender__icontains=search)
            | Q(product_category__icontains=search)
            | Q(transaction_id__iexact=search)
        )

    category = request.GET.get("category")
    if category and category != "all":
        qs = qs.filter(product_category=category)

    gender = request.GET.get("gender")
    if gender and gender != "all":
        qs = qs.filter(gender=gender)

    start, end = _parse_date(request.GET.get("start")), _parse_date(request.GET.get("end"))
    if start:
        qs = qs.filter(date__gte=start)
    if end:
        qs = qs.filter(date__lte=end)

    min_amount = request.GET.get("min_amount")
    max_amount = request.GET.get("max_amount")
    if min_amount:
        try:
            qs = qs.filter(total_amount__gte=int(min_amount))
        except ValueError:
            pass
    if max_amount:
        try:
            qs = qs.filter(total_amount__lte=int(max_amount))
        except ValueError:
            pass

    sort = SORTABLE_FIELDS.get(request.GET.get("sort", "transaction_id"), "transaction_id")
    direction = "-" if request.GET.get("order", "asc") == "desc" else ""
    qs = qs.order_by(direction + sort)

    try:
        page_size = min(max(int(request.GET.get("page_size", 25)), 1), 100)
    except ValueError:
        page_size = 25
    try:
        page = max(int(request.GET.get("page", 1)), 1)
    except ValueError:
        page = 1

    total = qs.count()
    offset = (page - 1) * page_size
    rows = list(qs[offset:offset + page_size].values(
        "transaction_id", "date", "customer_id", "gender", "age",
        "product_category", "quantity", "price_per_unit", "total_amount",
    ))
    for r in rows:
        r["date"] = r["date"].isoformat()

    return HttpResponse(_json({
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max((total + page_size - 1) // page_size, 1),
        "rows": rows,
    }), content_type="application/json")


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
@require_GET
def api_export_csv(request):
    """CSV export is disabled for this project."""
    return HttpResponse("CSV download is disabled.", status=404)

# ---------------------------------------------------------------------------
# Metadata & data quality
# ---------------------------------------------------------------------------
@require_GET
def api_meta(request):
    qs = SalesTransaction.objects.all()
    if not qs.exists():
        return HttpResponse(_json({"has_data": False}), content_type="application/json")
    agg = qs.aggregate(dmin=Min("date"), dmax=Max("date"))
    return HttpResponse(_json({
        "has_data": True,
        "categories": sorted(qs.values_list("product_category", flat=True).distinct()),
        "genders": sorted(qs.values_list("gender", flat=True).distinct()),
        "date_min": agg["dmin"].isoformat() if agg["dmin"] else None,
        "date_max": agg["dmax"].isoformat() if agg["dmax"] else None,
        "total_rows": qs.count(),
    }), content_type="application/json")


@require_GET
def api_data_quality(request):
    _, report = data_loader.load_csv(DEFAULT_DATASET_CSV)
    return HttpResponse(_json(report), content_type="application/json")


# ---------------------------------------------------------------------------
# JSON encoder
# ---------------------------------------------------------------------------
def _json(obj) -> str:
    def default(o):
        if isinstance(o, (dt.date, dt.datetime)):
            return o.isoformat()
        if isinstance(o, (dt.Period,)):  # pandas Period safety
            return str(o)
        if hasattr(o, "item"):
            return o.item()
        return str(o)

    return json.dumps(obj, default=default, ensure_ascii=False)
