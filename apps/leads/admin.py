"""Mini-CRM de leads en el admin de Wagtail."""

from __future__ import annotations

from wagtail import hooks
from wagtail.admin.viewsets.model import ModelViewSet

from apps.leads.models import Lead


class LeadViewSet(ModelViewSet):
    model = Lead
    menu_label = "Leads"
    menu_icon = "mail"
    menu_order = 200
    add_to_admin_menu = True

    list_display = [  # noqa: RUF012
        "created_at",
        "nombre",
        "empresa",
        "email",
        "servicio",
        "estado",
        "owner",
    ]
    list_per_page = 30
    search_fields = ["nombre", "empresa", "email", "telefono"]  # noqa: RUF012
    filters = ["estado", "servicio"]  # noqa: RUF012

    form_fields = [  # noqa: RUF012
        "nombre",
        "empresa",
        "cargo",
        "email",
        "telefono",
        "servicio",
        "mensaje",
        "estado",
        "owner",
        "notas",
    ]
    inspect_view_enabled = True


@hooks.register("register_admin_viewset")
def register_lead_viewset() -> LeadViewSet:
    return LeadViewSet()
