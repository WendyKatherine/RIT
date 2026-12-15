"""Leads del formulario de contacto.

Guardar en BD es la fuente de verdad: la notificacion por correo es un paso
posterior y reintentable. Campos `bitrix_id` / `sync_status` quedan listos
para la futura integracion con Bitrix (2027).
"""

from __future__ import annotations

from django.conf import settings
from django.db import models


class Lead(models.Model):
    class Estado(models.TextChoices):
        NUEVO = "nuevo", "Nuevo"
        CONTACTADO = "contactado", "Contactado"
        COTIZACION = "cotizacion", "Cotizacion"
        GANADO = "ganado", "Ganado"
        PERDIDO = "perdido", "Perdido"

    class NotifyStatus(models.TextChoices):
        PENDING = "pending", "Pendiente"
        SENT = "sent", "Enviado"
        ERROR = "error", "Error"

    nombre = models.CharField(max_length=120)
    empresa = models.CharField(max_length=150, blank=True)
    cargo = models.CharField(max_length=120, blank=True)
    email = models.EmailField()
    telefono = models.CharField(max_length=40)
    servicio = models.CharField(max_length=80)
    mensaje = models.TextField()

    consent = models.BooleanField(default=False)
    consent_text_version = models.CharField(max_length=20, blank=True)

    utm_source = models.CharField(max_length=120, blank=True)
    utm_medium = models.CharField(max_length=120, blank=True)
    utm_campaign = models.CharField(max_length=120, blank=True)
    utm_term = models.CharField(max_length=120, blank=True)
    utm_content = models.CharField(max_length=120, blank=True)
    gclid = models.CharField(max_length=120, blank=True)
    referrer = models.CharField(max_length=500, blank=True)
    landing_path = models.CharField(max_length=300, blank=True)

    ip_hash = models.CharField(max_length=64, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)

    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.NUEVO)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="leads",
    )
    notas = models.TextField(blank=True)

    notify_status = models.CharField(
        max_length=12, choices=NotifyStatus.choices, default=NotifyStatus.PENDING
    )
    notify_attempts = models.PositiveSmallIntegerField(default=0)
    notify_error = models.TextField(blank=True)

    bitrix_id = models.CharField(max_length=64, blank=True)
    sync_status = models.CharField(max_length=20, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]  # noqa: RUF012
        verbose_name = "Lead"
        verbose_name_plural = "Leads"

    def __str__(self) -> str:
        return f"{self.nombre} <{self.email}>"


class LeadEvent(models.Model):
    """Historial inmutable del lead (creacion, cambios de estado, notas)."""

    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="events")
    tipo = models.CharField(max_length=30)
    detalle = models.TextField(blank=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="lead_events",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # noqa: RUF012

    def __str__(self) -> str:
        return f"{self.lead_id} - {self.tipo}"
