import contextlib

from .base import *

SECRET_KEY = env("DJANGO_SECRET_KEY", default="django-insecure-solo-desarrollo")
DEBUG = env.bool("DJANGO_DEBUG", default=True)
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["*"])

# En desarrollo los estaticos se sirven desde los finders. Sin esto
# WhiteNoise busca STATIC_ROOT (que solo existe tras collectstatic) y
# avisa "No directory at .../static/" en cada request.
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True


with contextlib.suppress(ImportError):
    from .local import *
