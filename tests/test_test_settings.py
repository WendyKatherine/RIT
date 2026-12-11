"""Guarda de D-07: la suite corre con settings de test, no de desarrollo.

Si alguien vuelve a apuntar pytest a `config.settings.dev`, estos tests
fallan antes de que un bug de plantilla se esconda detras de DEBUG=True.
"""

import os

from django.conf import settings


def test_suite_uses_test_settings() -> None:
    """pytest no debe correr con los settings de desarrollo."""
    module = os.environ.get("DJANGO_SETTINGS_MODULE") or getattr(settings, "SETTINGS_MODULE", "")
    assert module == "config.settings.test"


def test_debug_is_off() -> None:
    """Con DEBUG=True Django devuelve tracebacks HTML y oculta errores reales."""
    assert settings.DEBUG is False


def test_testserver_is_allowed() -> None:
    """El test client usa Host: testserver; sin esto todo responde 400."""
    assert "testserver" in settings.ALLOWED_HOSTS


def test_password_hashing_is_fast() -> None:
    """PBKDF2 en cada usuario creado hace lenta la suite sin aportar nada."""
    assert settings.PASSWORD_HASHERS[0] == "django.contrib.auth.hashers.MD5PasswordHasher"


def test_media_is_isolated() -> None:
    """Los tests que suben imagenes no deben escribir en media/ del repo."""
    assert "rit-test-media-" in str(settings.MEDIA_ROOT)
