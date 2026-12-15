"""Notificacion de leads por correo, con estado para reintentos."""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone

from apps.leads.models import Lead, LeadEvent

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5


def _notify_email() -> str:
    return str(getattr(settings, "LEADS_NOTIFY_EMAIL", "wendy.gordo@ritenterprise.com.co"))


def build_subject(lead: Lead) -> str:
    empresa = lead.empresa or lead.nombre
    return f"[LEAD] {empresa} - {lead.servicio}"


def build_body(lead: Lead) -> str:
    base_url = str(getattr(settings, "WAGTAILADMIN_BASE_URL", "")).rstrip("/")
    lines = [
        "Nuevo lead desde el sitio web",
        "===============================",
        f"Nombre:     {lead.nombre}",
        f"Empresa:    {lead.empresa or '-'}",
        f"Cargo:      {lead.cargo or '-'}",
        f"Email:      {lead.email}",
        f"Telefono:   {lead.telefono}",
        f"Servicio:   {lead.servicio}",
        f"Mensaje:    {lead.mensaje}",
        "",
        f"Fecha:      {timezone.localtime(lead.created_at).strftime('%Y-%m-%d %H:%M')}",
        f"Landing:    {lead.landing_path or '-'}",
        f"Referrer:   {lead.referrer or '-'}",
        f"UTM source: {lead.utm_source or '-'}",
        f"UTM medium: {lead.utm_medium or '-'}",
        f"UTM camp.:  {lead.utm_campaign or '-'}",
        f"UTM term:   {lead.utm_term or '-'}",
        f"UTM content:{lead.utm_content or '-'}",
        f"GCLID:      {lead.gclid or '-'}",
        f"Consent:    {lead.consent} (v{lead.consent_text_version or '-'})",
        "",
        f"Ver en el admin: {base_url}/admin/leads/lead/{lead.pk}/",
    ]
    return "\n".join(lines)


def send_lead_notification(lead: Lead) -> bool:
    lead.notify_attempts += 1
    try:
        message = EmailMessage(
            subject=build_subject(lead),
            body=build_body(lead),
            from_email=str(
                getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@ritenterprise.com.co")
            ),
            to=[_notify_email()],
            reply_to=[lead.email],
        )
        message.send(fail_silently=False)
    except Exception as exc:
        lead.notify_status = Lead.NotifyStatus.ERROR
        lead.notify_error = str(exc)[:500]
        lead.save(update_fields=["notify_status", "notify_attempts", "notify_error"])
        logger.exception("lead %s: fallo enviando notificacion", lead.pk)
        return False

    lead.notify_status = Lead.NotifyStatus.SENT
    lead.notify_error = ""
    lead.save(update_fields=["notify_status", "notify_attempts", "notify_error"])
    LeadEvent.objects.create(lead=lead, tipo="notificado", detalle=f"Correo a {_notify_email()}")
    return True
