"""El login del admin muestra la marca del cliente."""

import pytest
from django.test import Client


@pytest.mark.django_db
def test_login_shows_client_branding() -> None:
    response = Client().get("/admin/login/")

    assert response.status_code == 200
    html = response.content.decode()
    assert "logo-rit-color.png" in html
    assert "RIT Enterprise Solutions" in html
