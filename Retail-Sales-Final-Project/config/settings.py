"""
Django settings for the OIBSIP Retail Sales Analytics Dashboard project.

This is the "backend configuration" of the application. It wires together:
  - the SQLite database (configurable to MySQL),
  - the analytics Django app (models, views, APIs),
  - templates (frontend HTML) and static files (CSS / JavaScript).
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Security
# ---------------------------------------------------------------------------
# NOTE: SECRET_KEY for a learning/portfolio project. In production, load it
# from an environment variable instead of hard-coding it.
SECRET_KEY = "django-insecure-oibsip-retail-analytics-portfolio-key-change-me"

DEBUG = True

ALLOWED_HOSTS = ["*"]   # dev server convenience; tighten for production

# ---------------------------------------------------------------------------
# Installed applications
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Local app: contains models, data-processing services, views and APIs
    "analytics.apps.AnalyticsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Project-level templates/ folder (frontend HTML lives here)
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
# Default: SQLite (zero configuration, perfect for this project).
# To use MySQL instead, see the commented block below.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
    # To switch to MySQL:
    # 1. pip install mysqlclient
    # 2. Replace the block above with:
    # "default": {
    #     "ENGINE": "django.db.backends.mysql",
    #     "NAME": "retail_sales_db",
    #     "USER": "root",
    #     "PASSWORD": "your_password",
    #     "HOST": "127.0.0.1",
    #     "PORT": "3306",
    # },
}

# ---------------------------------------------------------------------------
# Password validation (not actively used - the dashboard has no login)
# ---------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# Internationalisation
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"   # matches the data analyst's timezone
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static files (CSS, JavaScript) - the "frontend assets"
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Dataset & reports locations
# ---------------------------------------------------------------------------
DATASET_DIR = BASE_DIR / "dataset"
DEFAULT_DATASET_CSV = DATASET_DIR / "retail_sales_dataset.csv"
UPLOAD_DIR = DATASET_DIR / "uploads"
REPORTS_DIR = BASE_DIR / "reports"

# ---------------------------------------------------------------------------
# Caching - aggregates are recomputed only when the data changes
# ---------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "retail-analytics-cache",
        "TIMEOUT": 600,  # seconds
    }
}
