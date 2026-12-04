"""Hooks del admin de Wagtail: marca y orden del menu."""

from __future__ import annotations

from django.templatetags.static import static
from django.utils.html import format_html
from wagtail import hooks

# Orden editorial del menu principal. Lo que no este en la lista va al final.
MAIN_MENU_ORDER = ("explorer", "images", "documents", "snippets", "reports", "settings", "help")


@hooks.register("insert_global_admin_css")
def admin_brand_css() -> str:
    """Carga los tokens de marca del admin."""
    return format_html('<link rel="stylesheet" href="{}">', static("css/admin-brand.css"))


@hooks.register("construct_main_menu")
def reorder_main_menu(request: object, menu_items: list) -> None:
    """Deja Paginas primero y agrupa contenido antes de configuracion."""
    menu_items.sort(
        key=lambda item: (
            MAIN_MENU_ORDER.index(item.name)
            if getattr(item, "name", None) in MAIN_MENU_ORDER
            else len(MAIN_MENU_ORDER)
        )
    )
