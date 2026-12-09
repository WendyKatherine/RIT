"""Tests del menu construido desde el arbol (sin base de datos)."""

from types import SimpleNamespace
from typing import Any

from apps.common.navigation import footer_from_nav, menu_from_pages


def _page(pk: int, path: str, depth: int, title: str, slug: str, url: str) -> SimpleNamespace:
    return SimpleNamespace(pk=pk, path=path, depth=depth, title=title, slug=slug, url=url)


def test_menu_starts_with_inicio_and_uses_root_url() -> None:
    """El primer item es Inicio y su href sale del root, no de un string."""
    root = _page(1, "0001", 1, "Home", "home", "/es/")
    menu = menu_from_pages([], root)

    assert menu == [{"label": "Inicio", "href": "/es/", "route": "home", "children": []}]


def test_builds_top_level_and_direct_children() -> None:
    """Las secciones quedan arriba y sus hijas directas cuelgan de ellas."""
    root = _page(1, "0001", 1, "Home", "home", "/es/")
    soluciones = _page(2, "00010001", 2, "Soluciones", "soluciones", "/es/soluciones/")
    cloud = _page(3, "000100010001", 3, "Multicloud", "multicloud", "/es/soluciones/multicloud/")

    menu = menu_from_pages([soluciones, cloud], root)

    assert [item["label"] for item in menu] == ["Inicio", "Soluciones"]
    assert menu[1]["href"] == "/es/soluciones/"
    assert [child["label"] for child in menu[1]["children"]] == ["Multicloud"]


def test_keeps_path_order() -> None:
    """El orden del arbol es el orden del menu: no se reordena en Python."""
    root = _page(1, "0001", 1, "Home", "home", "/es/")
    a = _page(2, "00010001", 2, "Alfa", "alfa", "/es/alfa/")
    b = _page(3, "00010002", 2, "Beta", "beta", "/es/beta/")

    menu = menu_from_pages([a, b], root)

    assert [item["label"] for item in menu] == ["Inicio", "Alfa", "Beta"]


def test_orphan_page_is_ignored() -> None:
    """Una hija cuyo padre no esta en el menu no se promueve al nivel superior."""
    root = _page(1, "0001", 1, "Home", "home", "/es/")
    huerfana = _page(9, "000100050001", 3, "Huerfana", "huerfana", "/es/x/huerfana/")

    menu = menu_from_pages([huerfana], root)

    assert [item["label"] for item in menu] == ["Inicio"]


def test_footer_splits_sections_and_company() -> None:
    """Con hijos es columna de seccion; sin hijos cae en Compania."""
    nav: list[dict[str, Any]] = [
        {"label": "Inicio", "href": "/es/", "route": "home", "children": []},
        {
            "label": "Soluciones",
            "href": "/es/soluciones/",
            "route": "soluciones",
            "children": [{"label": "Cloud", "href": "/es/soluciones/cloud/"}],
        },
        {
            "label": "Nosotros",
            "href": "/es/nosotros/",
            "route": "nosotros",
            "children": [],
        },
    ]
    legal: list[dict[str, str]] = [{"label": "Politica", "href": "/es/politicas/x/"}]

    footer = footer_from_nav(nav, legal)

    assert [s["label"] for s in footer["footer_sections"]] == ["Soluciones"]
    assert footer["footer_sections"][0]["children"][0]["label"] == "Cloud"
    assert [c["label"] for c in footer["footer_company"]] == ["Inicio", "Nosotros"]
    assert footer["footer_legal"][0]["label"] == "Politica"


def test_footer_handles_legacy_nav_without_children_key() -> None:
    """El NAV legado no trae la clave children en los items directos."""
    nav: list[dict[str, Any]] = [
        {"label": "Inicio", "href": "/"},
        {"label": "Nosotros", "href": "/nosotros/"},
    ]

    footer = footer_from_nav(nav, [])

    assert [c["label"] for c in footer["footer_company"]] == ["Inicio", "Nosotros"]
    assert footer["footer_sections"] == []
