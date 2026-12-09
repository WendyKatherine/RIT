"""Context processors globales — navegación y footer del sitio.

El menú y el footer se construyen desde el árbol de páginas de Wagtail:
orden = orden del árbol, visibilidad = show_in_menus. No hay listas de
enlaces hardcodeadas (D-05).
"""

from django.http import HttpRequest

from apps.common.navigation import footer_from_nav, legal_links, menu_for_request
from apps.common.theme import (
    get_cookie_theme,
    theme_action_label,
    theme_next_state,
    theme_status_label,
)


def global_nav(request: HttpRequest) -> dict:
    """Expone menú y footer derivados del árbol de páginas."""
    nav = menu_for_request(request)
    return {"nav": nav, **footer_from_nav(nav, legal_links(request))}


def seo(request: object) -> dict:
    """Expone URL canonica y el interruptor de indexado a las plantillas."""
    from django.conf import settings

    site_url = getattr(settings, "SITE_URL", "").rstrip("/")
    path = getattr(request, "path", "/")
    return {
        "seo_indexable": getattr(settings, "SEO_INDEXABLE", False),
        "site_url": site_url,
        "canonical_url": f"{site_url}{path}",
        "gtm_id": getattr(settings, "GTM_ID", ""),
        "ga4_id": getattr(settings, "GA4_MEASUREMENT_ID", ""),
    }


def event_popup(request: object) -> dict:
    from apps.home.models import EventPopup

    popup = EventPopup.objects.filter(is_active=True).order_by("-id").first()
    return {"event_popup": popup}


def theme(request: HttpRequest) -> dict[str, str]:
    data_theme = get_cookie_theme(request)
    next_theme = theme_next_state(data_theme)
    theme_toggle_label = theme_action_label(next_theme)

    dict_theme = {
        "theme": data_theme,
        "next_theme": next_theme,
        "theme_toggle_label": theme_toggle_label,
        "theme_status": theme_status_label(data_theme),
    }

    return dict_theme
