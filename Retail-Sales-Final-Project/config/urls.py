"""Root URL configuration: routes page URLs and API URLs."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("analytics.urls")),
]
