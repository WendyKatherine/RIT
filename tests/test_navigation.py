"""Tests del menu construido desde el arbol (sin base de datos)."""

from types import SimpleNamespace

from apps.common.navigation import menu_from_pages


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
