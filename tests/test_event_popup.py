"""El popup solo se expone en el sitio cuando está activo."""

import pytest
from django.test import RequestFactory

from apps.home.models import EventPopup
from config.context_processors import event_popup


@pytest.mark.django_db
def test_active_popup_is_exposed() -> None:
    EventPopup.objects.create(title="Activo", is_active=True)
    EventPopup.objects.create(title="Inactivo", is_active=False)

    context = event_popup(RequestFactory().get("/"))

    assert context["event_popup"].title == "Activo"


@pytest.mark.django_db
def test_no_active_popup_returns_none() -> None:
    EventPopup.objects.create(title="Inactivo", is_active=False)

    context = event_popup(RequestFactory().get("/"))

    assert context["event_popup"] is None
