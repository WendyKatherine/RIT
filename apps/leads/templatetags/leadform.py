"""Tags del formulario de contacto (timestamp firmado y site key de Turnstile)."""

from __future__ import annotations

from django import template
from django.conf import settings

from apps.leads.antispam import make_form_ts

register = template.Library()


@register.simple_tag
def lead_form_ts() -> str:
    return make_form_ts()


@register.simple_tag
def turnstile_site_key() -> str:
    return str(getattr(settings, "TURNSTILE_SITE_KEY", ""))
