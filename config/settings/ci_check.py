"""Settings para el check de despliegue en CI.

Hereda production y silencia solo dos avisos que son una decision del
proyecto, no un olvido:

- security.W005 (HSTS includeSubDomains): activarlo con HSTS de un ano
  dejaria inaccesibles por HTTPS los subdominios que no lo soporten, y no
  hay inventario de subdominios.
- security.W021 (HSTS preload): solo aplica si el dominio se envia a la
  lista de preload de los navegadores; es decision de negocio/ops.

Cualquier otro aviso de seguridad sigue fallando el check.
"""

from .production import *  # noqa: F403

SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]
