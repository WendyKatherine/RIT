"""Reintenta enviar la notificacion de leads pendientes o con error."""

from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.leads.models import Lead
from apps.leads.notifications import MAX_ATTEMPTS, send_lead_notification


class Command(BaseCommand):
    help = "Reenvia la notificacion de correo de los leads pendientes o con error."

    def handle(self, *args: object, **options: object) -> None:
        pendientes = Lead.objects.filter(
            notify_status__in=[Lead.NotifyStatus.PENDING, Lead.NotifyStatus.ERROR],
            notify_attempts__lt=MAX_ATTEMPTS,
        )
        enviados = 0
        for lead in pendientes:
            if send_lead_notification(lead):
                enviados += 1
        total = pendientes.count()
        self.stdout.write(f"Leads pendientes procesados: {total} - enviados: {enviados}")
