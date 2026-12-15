"""Formulario de contacto: validacion server-side."""

from __future__ import annotations

from django import forms

SERVICIOS = [
    "Multicloud e Infraestructura",
    "Ciberseguridad",
    "Comunicaciones Avanzadas",
    "Espacios de Trabajo Inteligentes",
    "Digitalizacion de Procesos",
    "Productos Dell",
    "Consultoria",
    "Otro",
]

SERVICIO_CHOICES = [(s, s) for s in SERVICIOS]

UTM_FIELDS = ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid")


class LeadForm(forms.Form):
    nombre = forms.CharField(max_length=120)
    empresa = forms.CharField(max_length=150, required=False)
    cargo = forms.CharField(max_length=120, required=False)
    email = forms.EmailField(max_length=254)
    telefono = forms.CharField(max_length=40)
    servicio = forms.ChoiceField(choices=SERVICIO_CHOICES)
    mensaje = forms.CharField(max_length=2000)
    consent = forms.BooleanField(required=True)

    # Anti-spam (no visibles)
    website = forms.CharField(required=False)  # honeypot
    form_ts = forms.CharField(required=False)

    # Atribucion
    utm_source = forms.CharField(max_length=120, required=False)
    utm_medium = forms.CharField(max_length=120, required=False)
    utm_campaign = forms.CharField(max_length=120, required=False)
    utm_term = forms.CharField(max_length=120, required=False)
    utm_content = forms.CharField(max_length=120, required=False)
    gclid = forms.CharField(max_length=120, required=False)
    referrer = forms.CharField(max_length=500, required=False)
    landing_path = forms.CharField(max_length=300, required=False)

    def clean_nombre(self) -> str:
        return self.cleaned_data["nombre"].strip()

    def clean_mensaje(self) -> str:
        return self.cleaned_data["mensaje"].strip()

    def clean_telefono(self) -> str:
        return self.cleaned_data["telefono"].strip()
