# Retail Sales Analytics Dashboard

A professional **Full-Stack Data Analytics Web Application** built for the
OIBSIP Data Analytics internship. It transforms the original *Retail Sales
Data Analysis* notebook project into an industry-standard BI product:

- **Backend:** Python, Django, Pandas, NumPy, SQLite (ORM models + JSON APIs)
- **Frontend:** HTML5, CSS3, JavaScript (ES6), Bootstrap 5, Chart.js
- **Data:** the original, unmodified 1,000-row retail sales dataset
- **Guarantee:** every KPI, chart and insight is computed from the real dataset
  and verified against the original notebook results (`verify_analysis` command)

---

## 1. Quick start (VS Code + PowerShell)

### Step 0 - Open the project
```powershell
cd C:\path\to\OIBSIP-Retail-Sales-Dashboard
code .
```

### Step 1 - Create and activate a virtual environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
> If PowerShell blocks the activation script ("running scripts is disabled"),
> run once as administrator:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### Step 2 - Install dependencies
```powershell
pip install -r requirements.txt
```

### Step 3 - Create the database and import the dataset
```powershell
python manage.py migrate
python manage.py import_sales_data
```
The import command validates the CSV, cleans it, loads 1,000 transactions
into SQLite and prints a full data-quality report.

### Step 4 - Verify the analysis matches the original notebook
```powershell
python manage.py verify_analysis
```
Expected output: `ALL CHECKS PASSED`.

### Step 5 - Run the development server
```powershell
python manage.py runserver
```
Open **http://127.0.0.1:8000/** in your browser. Done!

### Optional extras
```powershell
python manage.py test                       # run the 11 automated tests
python manage.py createsuperuser            # Django admin at /admin/
python manage.py import_sales_data --csv path\to\other.csv   # load another CSV
```

---

## 2. Project structure

```
OIBSIP-Retail-Sales-Dashboard/
├── manage.py                     Django command-line utility
├── requirements.txt              Python dependencies
├── db.sqlite3                    SQLite database (created by migrate/import)
│
├── config/                       BACKEND - Django project configuration
│   ├── settings.py               DB, templates, static, dataset paths, cache
│   ├── urls.py                   Root URL routing
│   └── wsgi.py / asgi.py         Deployment entry points
│
├── analytics/                    BACKEND - the application
│   ├── models.py                 SalesTransaction + DatasetImportLog tables
│   ├── views.py                  Page views (return HTML)
│   ├── api_views.py              JSON API endpoints (return data)
│   ├── urls.py                   Page + API routes
│   ├── tests.py                  11 automated tests
│   ├── services/                 DATA PROCESSING layer
│   │   ├── data_loader.py        Step 1: CSV loading + validation
│   │   ├── data_cleaner.py       Step 2: cleaning + preprocessing
│   │   ├── analytics_engine.py   Step 3: KPIs, trends, EDA, insights
│   │   └── data_service.py       Step 4: SQLite -> pandas -> cached JSON
│   └── management/commands/
│       ├── import_sales_data.py  CSV -> validation -> cleaning -> SQLite
│       └── verify_analysis.py    Parity check vs original notebook
│
├── templates/analytics/          FRONTEND - HTML (Django templates)
│   ├── base.html                 Sidebar layout, topbar, theme toggle
│   ├── dashboard.html            Overview: KPIs + 5 charts + insights
│   ├── sales.html                Monthly/quarterly/category sales
│   ├── customers.html            Gender + age-group demographics
│   ├── products.html             Category performance
│   ├── insights.html             Statistics, heatmap, insights, recommendations
│   ├── data_explorer.html        Searchable/sortable/filterable data table
│   └── data_pipeline.html        Data flow + live data-quality report
│
├── static/
│   ├── css/style.css             Design system (light + dark themes)
│   └── js/                       FRONTEND JavaScript
│       ├── common.js             Theme, sidebar, fetch helpers, Chart defaults
│       ├── filters.js            Shared filter-bar logic
│       ├── dashboard.js / sales.js / customers.js / products.js
│       ├── insights.js / data_explorer.js / data_pipeline.js
│
├── dataset/
│   └── retail_sales_dataset.csv  ORIGINAL dataset (never modified)
│
├── docs/                         DOCUMENTATION
│   ├── ARCHITECTURE.md           System architecture & design decisions
│   ├── DATA_FLOW.md              CSV -> dashboard, step by step
│   └── API_REFERENCE.md          Every endpoint with parameters + examples
│
└── reports/                      CSV exports land here when downloaded
```

---

## 3. Pages

| Page | Route | What it shows |
|---|---|---|
| Dashboard | `/` | KPI cards (Revenue 456,000 / 1,000 transactions / Avg 456.00 / 1,000 customers / 2,514 units), monthly trend, quarterly bars, category & gender doughnuts, age-group bars, key insights |
| Sales Analysis | `/sales/` | Monthly revenue + transactions (dual axis), monthly revenue by category (stacked), quarterly performance, monthly table |
| Customers | `/customers/` | Gender split & revenue, age-group mix, revenue & avg spend by age group, category preference by gender, age-group summary table |
| Products | `/products/` | Revenue by category, quantity vs transactions, full performance table |
| Insights & EDA | `/insights/` | Descriptive statistics (mean/median/mode/std), correlation heatmap, auto-generated insights & recommendations |
| Data Explorer | `/data-explorer/` | Server-side search, category/gender/date/amount filters, sortable columns, pagination, CSV download |
| Data Pipeline | `/data-pipeline/` | The complete data flow, live data-quality report, import log |

**Global features:** date-range + category + gender filters on every analytics
page, downloadable CSV report honouring the active filters, light/dark mode
(persisted in localStorage), fully responsive sidebar layout.

---

## 4. Data integrity guarantees

1. The original CSV is preserved untouched in `dataset/`.
2. `python manage.py verify_analysis` compares **55 values** (revenue, gender
   counts, age groups, category figures, all 13 monthly totals, all 5
   quarterly totals, 16 descriptive statistics, 2 correlations) against the
   results published in the original notebook. All must match exactly.
3. The insights engine reproduces the notebook's logic, including excluding
   the partial January 2024 month (only 2024-01-01, revenue 1,530) from
   best/worst month comparisons.
4. No number in the frontend is hard-coded - the JavaScript only renders what
   the Django APIs return.

---

## 5. Switching from SQLite to MySQL

1. Create a database: `CREATE DATABASE retail_sales_db;`
2. `pip install mysqlclient`
3. In `config/settings.py` replace the `DATABASES` block (a ready-made
   commented MySQL block is included in the file).
4. `python manage.py migrate` then `python manage.py import_sales_data`

---

## 6. Deploying to GitHub

```powershell
git init
git add .
git commit -m "Retail Sales Analytics Dashboard - Django full-stack project"
git branch -M main
git remote add origin https://github.com/<username>/retail-sales-analytics-dashboard.git
git push -u origin main
```
`.gitignore` already excludes `venv/`, `db.sqlite3`, `__pycache__/` and
generated reports, so the repository stays clean.
