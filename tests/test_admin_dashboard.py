"""El dashboard del admin muestra el mapa de contenido del sitio."""

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from wagtail.models import Page, Site


@pytest.mark.django_db
def test_dashboard_shows_content_overview() -> None:
    """El panel aparece aunque no haya páginas hijas que listar."""
    root = Page.get_first_root_node()
    Site.objects.update(is_default_site=False)
    Site.objects.create(
        hostname="testserver",
        port=80,
        site_name="Test",
        root_page=root,
        is_default_site=True,
    )

    user = get_user_model().objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="test-pass-123",
    )
    client = Client()
    client.force_login(user)

    response = client.get("/admin/")

    assert response.status_code == 200
    assert "Contenido del sitio" in response.content.decode()
