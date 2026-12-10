"""Hooks del admin de Wagtail: marca y orden del menu."""

from __future__ import annotations

from typing import Any

from django.http import HttpRequest
from django.templatetags.static import static
from django.urls import reverse
from django.utils.html import format_html
from wagtail import hooks
from wagtail.admin.menu import Menu, MenuItem, SubmenuMenuItem
from wagtail.admin.ui.components import Component
from wagtail.models import Site

# Orden editorial del menu principal. Lo que no este en la lista va al final.
MAIN_MENU_ORDER = ("explorer", "images", "documents", "snippets", "reports", "settings", "help")


@hooks.register("insert_global_admin_css")
def admin_brand_css() -> str:
    """Carga los tokens de marca del admin."""
    return format_html('<link rel="stylesheet" href="{}">', static("css/admin-brand.css"))


def _pages_menu(request: HttpRequest) -> Menu:
    """Submenu de Pages: acceso directo a Inicio y a cada seccion."""
    items = [
        MenuItem(
            "Ver todas",
            reverse("wagtailadmin_explore_root"),
            name="explore-root",
            icon_name="folder-open-inverse",
            order=10,
        ),
    ]

    site = Site.find_for_request(request)
    root_page = site.root_page if site is not None else None
    if root_page is not None:
        items.append(
            MenuItem(
                root_page.get_admin_display_title(),
                reverse("wagtailadmin_explore", args=[root_page.pk]),
                name="explore-home",
                order=20,
            )
        )
        for page in root_page.get_children().live().order_by("path"):
            items.append(
                MenuItem(
                    page.get_admin_display_title(),
                    reverse("wagtailadmin_explore", args=[page.pk]),
                    name=f"explore-{page.pk}",
                    order=100,
                )
            )

    return Menu(items=items)


@hooks.register("construct_main_menu")
def reorder_main_menu(request: HttpRequest, menu_items: list) -> None:
    """Deja Paginas primero, con acceso directo a cada seccion."""
    for index, item in enumerate(menu_items):
        if item.name == "explorer":
            menu_items[index] = SubmenuMenuItem(
                item.label,
                _pages_menu(request),
                name=item.name,
                icon_name=item.icon_name,
                order=item.order,
            )
            break

    # Reports es herramienta de desarrollo (paginas bloqueadas, envejecidas,
    # uso por tipo, historial). El cliente no la usa; se puede reactivar
    # quitando este filtro.
    menu_items[:] = [item for item in menu_items if item.name != "reports"]

    menu_items.sort(
        key=lambda item: (
            MAIN_MENU_ORDER.index(item.name)
            if getattr(item, "name", None) in MAIN_MENU_ORDER
            else len(MAIN_MENU_ORDER)
        )
    )


# Items de Configuracion que el cliente no necesita y que ademas son riesgosos:
# Sites puede tumbar el sitio y Workflows no se usa. Usuarios, Grupos,
# Redirecciones, Locales y los Site settings siguen visibles.
HIDDEN_SETTINGS = {"sites", "workflows", "workflow-tasks"}


@hooks.register("construct_settings_menu")
def hide_settings_items(request: HttpRequest, menu_items: list) -> None:
    """Deja Configuracion con lo que el cliente si usa."""
    menu_items[:] = [item for item in menu_items if item.name not in HIDDEN_SETTINGS]


class ContentOverviewPanel(Component):
    """Mapa de contenido del sitio para el dashboard del admin.

    No cambia el arbol ni las URLs: solo agrega accesos directos de edicion
    para Inicio y cada seccion con sus hijas.
    """

    name = "content_overview"
    template_name = "wagtailadmin/home/content_overview.html"
    order = 10

    def get_context_data(self, parent_context: dict) -> dict:
        context = super().get_context_data(parent_context)
        request = parent_context["request"]
        site = Site.find_for_request(request)
        root_page = site.root_page if site is not None else None

        sections: list[dict[str, Any]] = []
        if root_page is not None:
            for page in root_page.get_children().live().order_by("path"):
                sections.append(
                    {
                        "page": page,
                        "children": list(page.get_children().live().order_by("path")),
                    }
                )

        context["root_page"] = root_page
        context["sections"] = sections
        return context


@hooks.register("construct_homepage_panels")
def add_content_overview_panel(request: object, panels: list) -> None:
    """Pone el mapa de contenido primero en el dashboard."""
    panels.insert(0, ContentOverviewPanel())
