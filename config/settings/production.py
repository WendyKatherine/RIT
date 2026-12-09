import contextlib

from django.contrib.staticfiles.storage import ManifestStaticFilesStorage

from .base import *

SECRET_KEY = env("DJANGO_SECRET_KEY")  # requerida (sin default: falla si falta)
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")  # requerida

# --- Hardening de produccion (D-03) ---
# nginx termina TLS y reenvia X-Forwarded-Proto: sin esto, Django cree que
# la request es http y entra en un loop de redirect.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# HSTS: un ano por defecto. Si TLS se rompe, se baja con la env y se espera
# a que expire el max-age; no se puede deshacer desde el servidor.
SECURE_HSTS_SECONDS = env.int("DJANGO_SECURE_HSTS_SECONDS", default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
# No se activan includeSubDomains ni preload por decision del proyecto:
# incluir subdominios sin inventario puede dejar inaccesibles los que no
# sirvan HTTPS, y preload es una decision de ops. El check de CI silencia
# solo esos dos avisos (config/settings/ci_check.py).
SECURE_HSTS_PRELOAD = False

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
# DENY global. El preview de Wagtail fija SAMEORIGIN en su propia vista,
# asi que el iframe del admin sigue funcionando.
X_FRAME_OPTIONS = "DENY"

# Origenes extra para POST (p. ej. dominio con www). Vacio por defecto.
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])

# ManifestStaticFilesStorage is recommended in production, to prevent
# outdated JavaScript / CSS assets being served from cache
# (e.g. after a Wagtail upgrade).
# See https://docs.djangoproject.com/en/5.2/ref/contrib/staticfiles/#manifeststaticfilesstorage


class NonStrictManifestStaticFilesStorage(ManifestStaticFilesStorage):
    """Manifest que no tumba la web si falta una entrada.

    Si `collectstatic` se ejecuta con los settings equivocados (p. ej. los de
    dev), `staticfiles.json` queda desactualizado y cada `{% static %}` de un
    asset nuevo lanzaba `ValueError` -> 500 en todo el sitio. Con
    `manifest_strict = False` se sirve la ruta sin hash (el archivo existe
    igual) y la página sigue funcionando.
    """

    manifest_strict = False


STORAGES["staticfiles"]["BACKEND"] = (
    "config.settings.production.NonStrictManifestStaticFilesStorage"
)


with contextlib.suppress(ImportError):
    from .local import *
