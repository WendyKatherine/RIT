"""Settings para la suite de tests (D-07).

Hereda de base, no de dev. Diferencias deliberadas:

- DEBUG=False: un error de plantilla debe fallar como en produccion, no
  devolver un traceback HTML que el test ni siquiera mira.
- ALLOWED_HOSTS fijos: el test client usa "testserver"; no se depende de
  DJANGO_ALLOWED_HOSTS del .env de cada maquina.
- PASSWORD_HASHERS rapido: PBKDF2 es el costo mas alto de crear usuarios en
  tests; MD5 no aporta seguridad porque la base es efimera.
- MEDIA_ROOT en un directorio temporal: los tests que suben imagenes no
  ensucian media/ del repo.

La base de datos sigue siendo la de DATABASE_URL (Postgres de compose): no
se cambia el motor en tests, porque un test que pasa en sqlite y falla en
Postgres no prueba nada.
"""

import tempfile
from pathlib import Path

from .base import *

SECRET_KEY = "test-only-not-a-secret"
DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

# Sin esto WhiteNoise busca STATIC_ROOT (que no existe sin collectstatic) en
# cada request del test client y llena la salida de warnings.
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Media aislada por sesion de pytest.
MEDIA_ROOT = Path(tempfile.mkdtemp(prefix="rit-test-media-"))

# Los tests de SEO verifican el bloqueo por defecto; dejarlo explicito evita
# que un .env local lo cambie sin que nadie lo note.
SEO_INDEXABLE = False
