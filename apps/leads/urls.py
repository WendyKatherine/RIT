"""URLs de la app de leads (se incluyen dentro de i18n_patterns)."""

from django.urls import path

from apps.leads.views import lead_submit

urlpatterns = [
    path("contacto/enviar/", lead_submit, name="lead_submit"),
]
