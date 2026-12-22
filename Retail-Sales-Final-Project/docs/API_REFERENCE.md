# API Reference

Base URL: `http://127.0.0.1:8000` · All endpoints are GET and return JSON
(unless stated otherwise).

## Shared filter parameters

Analytics endpoints accept these optional query parameters:

| Parameter | Type | Example | Description |
|---|---|---|---|
| `start` | ISO date | `2023-05-01` | Include transactions on/after this date |
| `end` | ISO date | `2023-05-31` | Include transactions on/before this date |
| `category` | string | `Electronics` or `all` | Filter by product category |
| `gender` | string | `Female` or `all` | Filter by gender |

Example: `/api/kpi/?start=2023-05-01&end=2023-05-31&category=all`

---

## Endpoints

### GET /api/kpi/
Headline KPIs. Add `&compare=1` to also receive the previous-period values
and percentage change per KPI.
```json
{
  "total_revenue": 456000,
  "total_transactions": 1000,
  "avg_transaction_value": 456.0,
  "total_customers": 1000,
  "total_quantity": 2514,
  "avg_price_per_unit": 179.89
}
```

### GET /api/dashboard/
One combined payload (KPIs, monthly, quarterly, monthly-by-category,
category performance, gender, age groups, age-by-gender, gender-by-category,
statistics, correlation, insights). Used by the Dashboard page.

### GET /api/monthly-sales/
`{"monthly": {"labels": ["2023-01", ...], "revenue": [...], "transactions": [...]},
  "monthly_category": {"labels": [...], "categories": [...], "series": {...}}}`

### GET /api/quarterly-sales/
`{"quarterly": {"labels": ["2023Q1", ...], "revenue": [...], "transactions": [...]}}`

### GET /api/category-performance/
```json
{
  "categories": ["Electronics", "Clothing", "Beauty"],
  "rows": [
    {"category": "Electronics", "revenue": 156905, "quantity": 849,
     "transactions": 342, "avg_transaction": 458.79, "customers": 342,
     "revenue_share_pct": 34.4}
  ]
}
```

### GET /api/demographics/
`{"gender": {"labels": ["Female","Male"], "customers": [...], "revenue": [...], "pct": [...]},
  "age_groups": {"labels": ["18-25","26-35","36-45","46-55","56+"], "customers": [...], "revenue": [...], "avg_spend": [...]}}`

### GET /api/correlation/
Pearson correlation matrix of Age, Quantity, Price per Unit, Total Amount.
```json
{"columns": ["Age", "Quantity", "Price per Unit", "Total Amount"],
 "matrix": [[1.0, -0.02, -0.04, -0.06], ...]}
```

### GET /api/statistics/
Descriptive statistics (mean/median/mode/std/min/max) for the four numeric
columns - the same metrics as the original notebook.

### GET /api/insights/
Auto-generated business insights, numbered recommendations, notes and the
list of partial months excluded from month comparisons.

### GET /api/transactions/
Server-side processing for the Data Explorer table.

| Parameter | Values |
|---|---|
| `search` | free text (customer, gender, category, transaction ID) |
| `category`, `gender` | exact match, or `all` |
| `start`, `end` | date range |
| `min_amount`, `max_amount` | integer bounds on Total Amount |
| `sort` | transaction_id, date, customer_id, gender, age, product_category, quantity, price_per_unit, total_amount |
| `order` | `asc` / `desc` |
| `page` | 1-based page number |
| `page_size` | 1-100 (default 25) |

```json
{"total": 342, "page": 1, "page_size": 25, "pages": 14, "rows": [...]}
```

### GET /api/export/csv/
Downloads a CSV report honouring all analytics filters. Response is
`text/csv` with `Content-Disposition: attachment`.

### GET /api/meta/
Filter metadata: `has_data`, `categories`, `genders`, `date_min`, `date_max`,
`total_rows`.

### GET /api/data-quality/
Runs live validation of `dataset/retail_sales_dataset.csv` and returns the
full validation report (checks, warnings, errors, date range, verdict).
