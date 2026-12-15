"""Pruebas del formulario de contacto y la captura de leads."""

import time

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.test import Client, override_settings
from django.urls import reverse

from apps.leads.antispam import make_form_ts
from apps.leads.models import Lead


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    cache.clear()


def _payload(**overrides: str) -> dict[str, str]:
    data = {
        "nombre": "Ana Perez",
        "empresa": "ACME",
        "email": "ana@example.com",
        "telefono": "+57 300 000 0000",
        "servicio": "Ciberseguridad",
        "mensaje": "Necesitamos un diagnostico",
        "consent": "on",
        "website": "",
        "form_ts": make_form_ts(time.time() - 10),
    }
    data.update(overrides)
    return data


@pytest.mark.django_db
def test_post_valido_crea_lead_y_envia_correo(
    client: Client, mailoutbox: list[EmailMessage]
) -> None:
    response = client.post(reverse("lead_submit"), _payload())
    assert response.status_code == 302
    assert "ok=1" in response["Location"]

    lead = Lead.objects.get()
    assert lead.email == "ana@example.com"
    assert lead.estado == Lead.Estado.NUEVO
    assert lead.notify_status == Lead.NotifyStatus.SENT
    assert lead.consent is True

    assert len(mailoutbox) == 1
    assert "ritenterprise.sas@gmail.com" in mailoutbox[0].to
    assert mailoutbox[0].reply_to == ["ana@example.com"]


@pytest.mark.django_db
@override_settings(LEADS_DEFAULT_OWNER_EMAIL="julian.alvarez@ritenterprise.com.co")
def test_post_valido_asigna_owner_por_defecto(client: Client) -> None:
    user_model = get_user_model()
    julian = user_model.objects.create_user(
        username="julian",
        email="julian.alvarez@ritenterprise.com.co",
        password="x",
    )
    client.post(reverse("lead_submit"), _payload())
    assert Lead.objects.get().owner == julian


@pytest.mark.django_db
def test_sin_consent_no_crea_lead(client: Client) -> None:
    response = client.post(reverse("lead_submit"), _payload(consent=""))
    assert response.status_code == 302
    assert "ok=1" not in response["Location"]
    assert Lead.objects.count() == 0


@pytest.mark.django_db
def test_honeypot_lleno_no_crea_lead(client: Client) -> None:
    response = client.post(reverse("lead_submit"), _payload(website="http://spam.example"))
    assert response.status_code == 302
    assert Lead.objects.count() == 0


@pytest.mark.django_db
def test_time_trap_rechaza_envio_inmediato(client: Client) -> None:
    response = client.post(reverse("lead_submit"), _payload(form_ts=make_form_ts(time.time())))
    assert response.status_code == 302
    assert "ok=1" not in response["Location"]
    assert Lead.objects.count() == 0


@pytest.mark.django_db
def test_si_falla_el_correo_el_lead_se_guarda(
    client: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    from django.core.mail import EmailMessage as _EmailMessage

    def boom(self: _EmailMessage, fail_silently: bool = False) -> int:
        raise RuntimeError("SMTP caido")

    monkeypatch.setattr(_EmailMessage, "send", boom)
    client.post(reverse("lead_submit"), _payload())

    lead = Lead.objects.get()
    assert lead.notify_status == Lead.NotifyStatus.ERROR
    assert lead.notify_attempts == 1
    assert "SMTP caido" in lead.notify_error


@pytest.mark.django_db
def test_rate_limit(client: Client) -> None:
    for _ in range(5):
        client.post(reverse("lead_submit"), _payload())
    assert Lead.objects.count() == 5

    response = client.post(reverse("lead_submit"), _payload())
    assert response.status_code == 302
    assert Lead.objects.count() == 5


@pytest.mark.django_db
def test_formulario_en_contacto_muestra_action(client: Client) -> None:
    response = client.get("/es/contacto/")
    assert response.status_code == 200
    html = response.content.decode()
    assert 'action="/es/contacto/enviar/"' in html
    assert 'name="csrfmiddlewaretoken"' in html
    assert 'name="form_ts"' in html
