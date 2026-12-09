"""Menu principal construido desde el arbol de paginas de Wagtail.

El orden es el del arbol (el editor lo cambia arrastrando en el explorador)
y la visibilidad la decide show_in_menus. Sin hrefs escritos a mano.

Contrato estructural de cada pagina: pk, path, depth, title, slug, url.
Se tipa con Any a proposito: en tests se usan stubs y Wagtail no publica
stubs propios, asi que un Protocol no aportaria chequeo real.
"""

from __future__ import annotations

from typing import Any

from django.http import HttpRequest
from wagtail.models import Page, Site


def _page_item(page: Any) -> dict[str, Any]:
    """Convierte una pagina en el shape que consumen header y footer."""
    return {
        "label": page.title,
        "href": page.url,
        "route": page.slug,
        "children": [],
    }


def _step_length(page: Any) -> int:
    """Largo de un segmento de path en Treebeard (4 por defecto)."""
    return max(1, len(page.path) // max(1, page.depth))


def menu_from_pages(pages: list[Any], root: Any) -> list[dict[str, Any]]:
    """Arma el menu de un nivel a partir de paginas ordenadas por path.

    Solo entran hijos directos del root (secciones) y sus hijos directos
    (subitems). Una pagina marcada cuyo padre no esta en el menu se ignora:
    colgarla del nivel superior romperia la jerarquia.
    """
    step = _step_length(root)
    items: dict[str, dict[str, Any]] = {}
    for page in pages:
        items[page.path] = _page_item(page)

    top: list[dict[str, Any]] = []
    for page in pages:
        item = items[page.path]
        parent_path = page.path[:-step]
        parent = items.get(parent_path)
        if parent is not None:
            parent["children"].append(item)
        elif page.depth == root.depth + 1:
            top.append(item)

    home = {"label": "Inicio", "href": root.url, "route": "home", "children": []}
    return [home, *top]


def menu_for_request(request: HttpRequest) -> list[dict[str, Any]]:
    """Devuelve el menu del sitio actual, o lista vacia si no hay arbol."""
    site = Site.find_for_request(request)
    if site is None or site.root_page is None:
        return []

    root = site.root_page
    pages = list(Page.objects.live().in_menu().descendant_of(root).order_by("path"))
    if not pages:
        return []
    return menu_from_pages(pages, root)


def legal_links(request: HttpRequest) -> list[dict[str, str]]:
    """Links legales: hijas de la pagina de politicas, sin marcarlas en el menu."""
    site = Site.find_for_request(request)
    if site is None or site.root_page is None:
        return []

    root = site.root_page
    policies = (
        Page.objects.live()
        .filter(slug="politicas", path__startswith=root.path)
        .order_by("path")
        .first()
    )
    if policies is None:
        return []
    return [
        {"label": page.title, "href": page.url}
        for page in policies.get_children().live().order_by("path")
    ]


def footer_from_nav(
    nav: list[dict[str, Any]], legal: list[dict[str, str]]
) -> dict[str, list[dict[str, Any]]]:
    """Reparte el menu en columnas de footer.

    Con hijos -> seccion con sublinks. Sin hijos -> columna Compania
    (Inicio entra por ahi porque no tiene hijas).
    """
    sections = [item for item in nav if item.get("children")]
    company = [item for item in nav if not item.get("children")]
    return {
        "footer_sections": sections,
        "footer_company": company,
        "footer_legal": legal,
    }
