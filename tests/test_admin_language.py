"""El admin se fuerza a español sin tocar el idioma del sitio."""

from collections.abc import Callable

from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory
from django.utils import translation

from apps.common.middleware import AdminLanguageMiddleware


def _capture_language() -> tuple[dict[str, str | None], Callable[[HttpRequest], HttpResponse]]:
    seen: dict[str, str | None] = {}

    def view(request: HttpRequest) -> HttpResponse:
        seen["language"] = translation.get_language()
        return HttpResponse()

    return seen, view


def test_admin_uses_spanish_even_with_english_browser() -> None:
    """Con Accept-Language en inglés, el admin sigue en español."""
    seen, view = _capture_language()
    request = RequestFactory().get("/admin/", HTTP_ACCEPT_LANGUAGE="en-US")

    with translation.override("en"):
        AdminLanguageMiddleware(view)(request)
        assert seen["language"] == "es"
        assert translation.get_language() == "en"


def test_site_keeps_the_request_language() -> None:
    """Fuera del admin, el middleware no cambia nada."""
    seen, view = _capture_language()
    request = RequestFactory().get("/es/")

    with translation.override("en"):
        AdminLanguageMiddleware(view)(request)
        assert seen["language"] == "en"
