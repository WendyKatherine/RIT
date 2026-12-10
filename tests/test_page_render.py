"""Un test de render por cada Page model (D-07).

Cada modelo se crea como hijo del root con los campos mínimos, se publica y se
pide su URL con el client. Si la plantilla revienta por un dato que asume, este
test lo muestra sin pasar por el admin ni por el CMS.
"""

import pytest
from django.test import Client
from wagtail.models import Page, Site

from apps.home.models import (
    ContactoPage,
    HomePage,
    InteriorPage,
    NosotrosPage,
    PoliticaPage,
    SeccionIndexPage,
    SolucionPage,
    SolucionesIndexPage,
)

PAGES = [
    pytest.param(HomePage, "home/home_page.html", id="home"),
    pytest.param(NosotrosPage, "home/nosotros_page.html", id="nosotros"),
    pytest.param(ContactoPage, "home/contacto_page.html", id="contacto"),
    pytest.param(SolucionesIndexPage, "home/soluciones_index.html", id="soluciones-index"),
    pytest.param(SolucionPage, "home/solucion_page.html", id="solucion"),
    pytest.param(SeccionIndexPage, "home/seccion_index.html", id="seccion-index"),
    pytest.param(InteriorPage, "home/interior_page.html", id="interior"),
    pytest.param(PoliticaPage, "home/politica_page.html", id="politica"),
]


@pytest.mark.django_db
@pytest.mark.parametrize(("model", "template"), PAGES)
def test_page_renders(model: type[Page], template: str) -> None:
    """Cada Page model se publica y responde 200 con su plantilla."""
    root = Page.get_first_root_node()
    Site.objects.update(is_default_site=False)
    Site.objects.filter(hostname="testserver").delete()
    Site.objects.create(
        hostname="testserver",
        port=80,
        site_name="Test",
        root_page=root,
        is_default_site=True,
    )

    page = model(title=f"Render {model.__name__}", slug=f"render-{model.__name__.lower()}")
    root.add_child(instance=page)
    page.save_revision().publish()

    url = page.url
    assert url is not None
    response = Client().get(url)

    assert response.status_code == 200
    assert template in [t.name for t in response.templates]
