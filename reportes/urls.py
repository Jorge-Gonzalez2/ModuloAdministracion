"""Rutas del módulo de reportes (se montan bajo ``/reportes/``)."""

from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("exportar/", views.exportar_csv, name="exportar_csv"),
    path("auditoria/", views.auditoria, name="auditoria"),
]
