# Data Flow - from CSV upload to dashboard visualisation

## The complete journey of one number

Example: "Total Revenue 456,000" on the Dashboard KPI card.

```
CSV row (1,2023-11-24,CUST001,Male,34,Beauty,3,50,150)
   │
   │  STEP 1 - Validation (analytics/services/data_loader.py)
   │  pandas reads the file; checks: required columns, missing values,
   │  duplicate Transaction IDs, invalid dates, negative amounts,
   │  business rule Total = Quantity × Price, category/gender domains.
   ▼
Clean DataFrame (1,000 rows × 9 columns, zero errors)
   │
   │  STEP 2 - Cleaning (analytics/services/data_cleaner.py)
   │  parses dates, drops empty rows/duplicates, trims whitespace,
   │  enforces dtypes, derives Month / Quarter / Age Group columns.
   ▼
Cleaned DataFrame + cleaning report
   │
   │  STEP 3 - Import (python manage.py import_sales_data)
   │  Django ORM bulk-inserts rows into SQLite inside one atomic
   │  transaction; writes a DatasetImportLog audit record; clears cache.
   ▼
SQLite table analytics_salestransaction (1,000 rows, indexed)
   │
   │  STEP 4 - Service layer (analytics/services/data_service.py)
   │  SELECT all rows → pandas DataFrame → apply user filters
   │  (start/end/category/gender) → cached per filter combination.
   ▼
Filtered DataFrame (e.g. May 2023 → 105 rows)
   │
   │  STEP 5 - Analytics engine (analytics/services/analytics_engine.py)
   │  kpis(): sum("Total Amount") = 53,150 for May 2023
   │  (all aggregates computed with pandas/numpy - never hard-coded)
   ▼
JSON payload {"total_revenue": 53150, ...}
   │
   │  STEP 6 - API (analytics/api_views.py  /api/kpi/?start=...&end=...)
   │  Django returns application/json with strict parameter parsing.
   ▼
Browser: dashboard.js fetch("/api/kpi/?start=2023-05-01&end=2023-05-31")
   │
   │  STEP 7 - Visualisation (static/js/dashboard.js)
   │  document.getElementById("kpi-revenue").textContent = "53,150"
   ▼
User sees the KPI card update instantly
```

## Where each original notebook step lives now

| Notebook script | In this application |
|---|---|
| 01_data_inspection.py | `data_loader.load_csv()` + Data Pipeline page quality report |
| 02_data_cleaning.py | `data_cleaner.clean_dataframe()` (runs during import) |
| 03_descriptive_statistics.py | `analytics_engine.descriptive_statistics()` → `/api/statistics/` → Insights page |
| 04_sales_analysis.py | `monthly_sales()`, `quarterly_sales()` → Sales Analysis page |
| 05_customer_analysis.py | `gender_analysis()`, `age_group_analysis()` → Customers page |
| 06_product_analysis.py | `category_performance()` → Products page |
| 07_correlation_heatmap.py | `correlation_matrix()` → `/api/correlation/` → heatmap on Insights page |
| 08_business_insights.py | `business_insights()` → `/api/insights/` → Dashboard + Insights page |

## The partial-month rule (important)

The dataset ends on 2024-01-01 - January 2024 contains only 2 rows
(revenue 1,530). The original notebook excluded it from best/worst month
comparisons, and so does `business_insights()` via `_partial_months()`.
The Data Pipeline page and the Insights page both surface this note
transparently instead of hiding it.

## Re-importing / replacing data

```
python manage.py import_sales_data                 # default dataset
python manage.py import_sales_data --csv path\to\file.csv
```

The command validates first; an invalid CSV is rejected with a clear error
and the database is left untouched. After a successful import the analytics
cache is cleared automatically.
