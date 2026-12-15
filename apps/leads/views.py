"""Vista POST del formulario de contacto."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.leads.antispam import client_ip_hash, rate_limited, time_trap_ok, turnstile_ok
from apps.leads.forms import LeadForm
from apps.leads.models import Lead, LeadEvent
from apps.leads.notifications import send_lead_notification

CONSENT_VERSION = "2026-12"


def _contact_url() -> str:
    # reverse('lead_submit') -> /es/contacto/enviar/ ; la pagina es la "padre"
    return reverse("lead_submit").replace("enviar/", "")


def _default_owner() -> Any:
    from django.contrib.auth import get_user_model

    email = str(getattr(settings, "LEADS_DEFAULT_OWNER_EMAIL", "")).strip()
    if not email:
        return None
    return get_user_model().objects.filter(email__iexact=email, is_active=True).first()


@require_POST
def lead_submit(request: HttpRequest) -> HttpResponse:
    ip_hash = client_ip_hash(request)
    if rate_limited(ip_hash):
        messages.error(request, "Demasiadas solicitudes. Intenta de nuevo en un minuto.")
        return redirect(_contact_url())

    # Honeypot: si viene lleno es un bot. Respuesta silenciosa de exito.
    if request.POST.get("website"):
        return redirect(f"{_contact_url()}?ok=1")

    if not time_trap_ok(request.POST.get("form_ts", "")):
        messages.error(request, "El formulario se envio demasiado rapido. Intenta de nuevo.")
        return redirect(_contact_url())

    if not turnstile_ok(request.POST.get("cf-turnstile-response", ""), request):
        messages.error(request, "No pudimos validar que seas humano. Recarga e intenta de nuevo.")
        return redirect(_contact_url())

    form = LeadForm(request.POST)
    if not form.is_valid():
        first_error = next(iter(form.errors.values()))[0]
        messages.error(request, f"Revisa el formulario: {first_error}")
        return redirect(_contact_url())

    data = form.cleaned_data
    owner = _default_owner()
    with transaction.atomic():
        lead = Lead.objects.create(
            nombre=data["nombre"],
            empresa=data.get("empresa", ""),
            cargo=data.get("cargo", ""),
            email=data["email"],
            telefono=data["telefono"],
            servicio=data["servicio"],
            mensaje=data["mensaje"],
            consent=data["consent"],
            consent_text_version=CONSENT_VERSION,
            utm_source=data.get("utm_source", ""),
            utm_medium=data.get("utm_medium", ""),
            utm_campaign=data.get("utm_campaign", ""),
            utm_term=data.get("utm_term", ""),
            utm_content=data.get("utm_content", ""),
            gclid=data.get("gclid", ""),
            referrer=request.POST.get("referrer", "")[:500],
            landing_path=request.POST.get("landing_path", "")[:300],
            ip_hash=ip_hash,
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
            owner=owner,
        )
        LeadEvent.objects.create(lead=lead, tipo="creado", detalle="Formulario web")

    # El lead ya esta en BD; la notificacion puede fallar y se reintenta despues.
    send_lead_notification(lead)
    messages.success(request, "Gracias. Recibimos tu mensaje y te contactaremos pronto.")
    return redirect(f"{_contact_url()}?ok=1")
