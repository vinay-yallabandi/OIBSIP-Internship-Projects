# Architecture

## 1. High-level architecture

The application follows the classic **three-tier web architecture**, implemented
with Django's MTV (Model-Template-View) pattern extended with a dedicated
data-processing service layer:

```
┌────────────────────────────────────────────────────────────────────┐
│  PRESENTATION TIER (Frontend)                                       │
│  HTML5 templates + CSS3 design system + JavaScript (ES6)            │
│  Bootstrap 5 layout · Chart.js visualisation · fetch() API calls    │
└──────────────────────────┬─────────────────────────────────────────┘
                           │  HTTP  (JSON over fetch, HTML over URLs)
┌──────────────────────────▼─────────────────────────────────────────┐
│  APPLICATION TIER (Backend - Django)                                │
│                                                                     │
│  analytics/urls.py ──► views.py      (page routes, HTML responses)  │
│        │              api_views.py   (JSON API routes)              │
│        │                                                 │          │
│        │    ┌────────────────────────────────────────────▼───────┐  │
│        │    │  SERVICE LAYER (data processing, pandas + numpy)   │  │
│        │    │  data_loader.py   validation                       │  │
│        │    │  data_cleaner.py  cleaning + feature derivation    │  │
│        │    │  analytics_engine.py  KPIs, trends, EDA, insights  │  │
│        │    │  data_service.py  DB→DataFrame→filter→cache→JSON   │  │
│        │    └────────────────────────────┬───────────────────────┘  │
│        │                                 │ Django ORM               │
└────────┼─────────────────────────────────┼──────────────────────────┘
         │                                 ▼
┌────────▼───────────────────────────────────────────────────────────┐
│  DATA TIER                                                          │
│  SQLite (analytics_salestransaction, analytics_datasetimportlog)    │
│  Source of truth: dataset/retail_sales_dataset.csv (read-only)      │
└─────────────────────────────────────────────────────────────────────┘
```

## 2. Why Django (MTV) + a service layer?

- **Models** (`analytics/models.py`) map the CSV rows to relational tables,
  giving indexed filtering, the Django admin and database portability
  (SQLite → MySQL is a settings change).
- **Views split by responsibility:** `views.py` returns HTML pages,
  `api_views.py` returns JSON. The frontend never computes business numbers.
- **Services** keep data processing testable and framework-agnostic - pure
  pandas functions that accept a DataFrame and return JSON-serialisable dicts.
  This mirrors the original notebook scripts (01-08) as reusable modules.
- **Management commands** (`import_sales_data`, `verify_analysis`) give the
  data pipeline a professional, repeatable CLI entry point.

## 3. Caching strategy

Aggregates are cached in Django's LocMem cache (10-minute timeout) keyed by
the filter parameters. Because the dataset only changes on import, every
import clears the cache - users always see fresh, correct numbers without
recomputing pandas aggregations on every request.

## 4. Security notes

- All analytics endpoints are GET-only (`@require_GET`).
- Query parameters are strictly parsed (`date.fromisoformat`, `int()` guards,
  whitelisted sort fields) - no raw SQL, no injection surface.
- CSRF protection is enabled by Django middleware.
- `SECRET_KEY` and `DEBUG` are dev defaults and documented for production
  hardening in `config/settings.py`.

## 5. Frontend design system

- Single `style.css` built on CSS custom properties; dark mode is one
  `data-theme="dark"` attribute swap (no duplicate stylesheets).
- Chart.js colours are theme-aware (`chartTheme()`), and charts are rebuilt
  on theme change so labels/grids/tooltips always match the theme.
- No animation libraries, no decorative motion - charts draw instantly
  (`Chart.defaults.animation = false`), matching enterprise BI conventions.
- Fully responsive: the sidebar collapses to an overlay under 992px,
  KPI cards re-grid via `auto-fit`, tables scroll inside their panels.
