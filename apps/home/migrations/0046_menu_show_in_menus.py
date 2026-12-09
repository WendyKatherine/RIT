"""Marca y ordena las paginas del menu actual (D-05).

Al activar el menu por arbol, las secciones aparecen en el orden de
creacion (Nosotros, Contacto, Soluciones...) y los dropdowns cambian.
El orden objetivo es el que el cliente ya aprobo en el NAV legado.

Se hace en la misma migracion que el flag para que el cambio sea atomico:
el deploy corre migrate y no queda una ventana con el orden equivocado.

Reverse: desmarca las paginas. NO restaura el orden previo, porque
dependia del orden de creacion de cada entorno y no es reproducible.
"""

from django.db import migrations
from wagtail.models import Page

MENU_PATHS = (
    "/home/nosotros/",
    "/home/contacto/",
    "/home/soluciones/",
    "/home/productos/",
    "/home/servicios/",
    "/home/consultoria/",
    "/home/soluciones/multicloud-infraestructura/",
    "/home/soluciones/ciberseguridad/",
    "/home/soluciones/comunicaciones-avanzadas/",
    "/home/soluciones/espacios-de-trabajo/",
    "/home/soluciones/digitalizacion-procesos/",
    "/home/productos/centros-de-datos/",
    "/home/productos/dell-apex/",
    "/home/productos/usuario-final/",
    "/home/servicios/centro-de-servicios/",
    "/home/servicios/instalacion/",
    "/home/servicios/monitoreo-gestion/",
    "/home/servicios/postventa/",
    "/home/consultoria/arquitectura-integracion/",
    "/home/consultoria/continuidad-negocio/",
    "/home/consultoria/migraciones-sap/",
    "/home/consultoria/plan-estrategico/",
)

TOP_ORDER = (
    "soluciones",
    "productos",
    "servicios",
    "consultoria",
    "nosotros",
    "contacto",
)

CHILD_ORDER = {
    "/home/soluciones/": (
        "multicloud-infraestructura",
        "ciberseguridad",
        "comunicaciones-avanzadas",
        "espacios-de-trabajo",
        "digitalizacion-procesos",
    ),
    "/home/productos/": ("centros-de-datos", "usuario-final", "dell-apex"),
    "/home/servicios/": (
        "centro-de-servicios",
        "monitoreo-gestion",
        "instalacion",
        "postventa",
    ),
    "/home/consultoria/": (
        "continuidad-negocio",
        "plan-estrategico",
        "arquitectura-integracion",
        "migraciones-sap",
    ),
}


def _reorder(parent_path: str, slugs: tuple[str, ...]) -> None:
    """Mueve las hijas al orden dado, por slug, dentro del mismo padre."""
    parent = Page.objects.filter(url_path=parent_path).first()
    if parent is None:
        return
    children = {child.slug: child for child in parent.get_children()}
    for slug in slugs:
        child = children.get(slug)
        if child is not None:
            child.move(parent, pos="last-child")


def forwards(apps, schema_editor) -> None:
    """Marca las paginas del menu y deja el orden aprobado por el cliente.

    Falla antes de tocar nada si el arbol de este entorno no tiene las 22
    paginas: es preferible un deploy que se corta a un menu incompleto.
    """
    found = set(
        Page.objects.filter(url_path__in=MENU_PATHS).values_list("url_path", flat=True)
    )
    missing = sorted(set(MENU_PATHS) - found)
    if missing:
        raise RuntimeError(
            "Menu: paginas no encontradas en este entorno: " + ", ".join(missing)
        )

    Page.objects.filter(url_path__in=MENU_PATHS).update(show_in_menus=True)
    # Politicas es solo footer: si alguien la marco, se desmarca.
    Page.objects.filter(url_path="/home/politicas/").update(show_in_menus=False)
    _reorder("/home/", TOP_ORDER)
    for parent_path, slugs in CHILD_ORDER.items():
        _reorder(parent_path, slugs)


def backwards(apps, schema_editor) -> None:
    """Desmarca las paginas. El orden queda como esta."""
    Page.objects.filter(url_path__in=MENU_PATHS).update(show_in_menus=False)


class Migration(migrations.Migration):
    dependencies = [("home", "0045_alter_homepage_body")]

    operations = [migrations.RunPython(forwards, backwards)]
