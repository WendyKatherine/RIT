"""Render de cada bloque de StreamField (cierre de D-07).

`test_page_render` crea las páginas con el body vacío: ninguna plantilla de
`templates/home/blocks/*` se ejecuta. Un error de plantilla dentro de un
bloque pasaba CI en verde porque nadie insertaba un bloque.

Este test inserta un bloque de cada tipo en una `SolucionPage` y exige 200.
El payload se construye recorriendo los propios `child_blocks`, así que un
campo nuevo queda cubierto sin tocar el test.
"""

from __future__ import annotations

import io
from typing import Any

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from PIL import Image as PILImage
from wagtail.blocks import (
    CharBlock,
    ChoiceBlock,
    IntegerBlock,
    ListBlock,
    StructBlock,
    TextBlock,
)
from wagtail.images.blocks import ImageChooserBlock
from wagtail.images.models import Image
from wagtail.models import Page, Site

from apps.home.models import SolucionPage

BLOCKS = SolucionPage._meta.get_field("body").stream_block.child_blocks


def _choice_value(block: ChoiceBlock) -> Any:
    """Primer valor real de un ChoiceBlock.

    En Wagtail 6 las opciones viven en `block.field` (un ChoiceField con
    choices callable); `block.choices` quedó en la tupla vacía de la clase.
    La opción vacía se descarta: no es una elección del editor.
    """
    choices = block.field.choices
    if callable(choices):
        choices = choices()
    pairs = [pair for pair in choices if str(pair[0]) != ""]
    if not pairs:
        raise AssertionError("ChoiceBlock sin opciones no vacías")
    return pairs[0][0]


def _sample(block: Any, image: Image) -> Any:
    """Devuelve un valor válido para cualquier Block del proyecto.

    Recorre StructBlock y ListBlock en profundidad: si mañana un bloque gana
    un campo, el test lo rellena solo.
    """
    if isinstance(block, StructBlock):
        return {name: _sample(child, image) for name, child in block.child_blocks.items()}
    if isinstance(block, ListBlock):
        return [_sample(block.child_block, image)]
    if isinstance(block, ImageChooserBlock):
        # Debe ser la instancia del modelo: get_prep_value serializa `value.pk`.
        return image
    if isinstance(block, ChoiceBlock):
        return _choice_value(block)
    if isinstance(block, IntegerBlock):
        return 1
    if isinstance(block, (CharBlock, TextBlock)):
        return "Texto de prueba"
    raise AssertionError(f"Tipo de bloque sin muestra definida: {type(block).__name__}")


@pytest.fixture
def block_image(db: None) -> Image:
    """Imagen real: los bloques con ImageChooserBlock llaman a `{% image %}`."""
    buffer = io.BytesIO()
    PILImage.new("RGB", (800, 450), (0, 27, 58)).save(buffer, format="PNG")
    image = Image.objects.create(
        title="Bloque de prueba",
        file=SimpleUploadedFile("bloque.png", buffer.getvalue(), content_type="image/png"),
    )
    assert image.pk is not None
    return image


def _publish_block(name: str, payload: Any) -> SolucionPage:
    """Publica una SolucionPage cuyo body tiene un único bloque."""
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

    page = SolucionPage(title=f"Bloque {name}", slug=f"bloque-{name.replace('_', '-')}")
    root.add_child(instance=page)
    page.body = [(name, payload)]
    page.save_revision().publish()
    return page


@pytest.mark.django_db
@pytest.mark.parametrize("name", sorted(BLOCKS), ids=sorted(BLOCKS))
def test_block_renders(name: str, block_image: Image) -> None:
    """Cada bloque de solución renderiza su plantilla y responde 200."""
    page = _publish_block(name, _sample(BLOCKS[name], block_image))
    url = page.url
    assert url is not None

    response = Client().get(url)

    assert response.status_code == 200
    template = getattr(BLOCKS[name].meta, "template", None)
    assert template is not None
    assert template in [t.name for t in response.templates]
