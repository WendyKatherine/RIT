# RIT Enterprise — Sitio Web (CMS)

[![CI](https://github.com/WendyKatherine/RIT/actions/workflows/ci.yml/badge.svg)](https://github.com/WendyKatherine/RIT/actions)

Sitio corporativo de **RIT Enterprise Solutions SAS** (`ritenterprise.com.co`), construido con **Django + Wagtail**. El contenido —hero, servicios, casos, políticas, datos de contacto— se edita desde el admin de Wagtail sin tocar código.

El front es server-side: templates de Django, CSS con design tokens y **JavaScript vanilla**. No hay framework de front. GSAP se usa solo para animaciones atadas al scroll y el sitio sigue funcionando sin JS. La regla completa está en el [ADR 0001](docs/adr/0001-estructura-de-apps.md).

## Stack

| Capa | Tecnología |
|---|---|
| Framework | Django 5.2 LTS |
| CMS | Wagtail 7.4 LTS (StreamField, i18n, traducción) |
| Base de datos | PostgreSQL 16 (Docker, host 5433) |
| Gestión de proyecto | uv (pyproject + lock) |
| Configuración | django-environ (variables de entorno, `.env`) |
| Front | Templates server-side + CSS con design tokens + JS vanilla |
| Calidad | ruff · mypy estricto (django-stubs) · pytest (pytest-django) |
| CI | GitHub Actions (lint, tipos, migraciones, tests con Postgres real) |

## Requisitos

- Python ≥ 3.12
- [uv](https://docs.astral.sh/uv/) (gestor de dependencias)
- Docker (para Postgres local)

## Puesta en marcha (local)

```bash
git clone https://github.com/WendyKatherine/RIT.git
cd rit-website

make setup     # uv sync + .env desde .env.example + Postgres + migraciones
make secret    # opcional: genera una SECRET_KEY para pegar en .env
make run       # servidor de desarrollo con autoreload
```

`make setup` copia `.env.example` solo si no existe `.env`, y espera el
healthcheck de Postgres antes de migrar. Si ya tenés el proyecto, `make run`
levanta la base si hace falta.

- Sitio: <http://localhost:8000/es/>
- Admin de Wagtail: <http://localhost:8000/admin/>
- Django admin: <http://localhost:8000/django-admin/>
- La raíz `/` redirige con 301 a `/es/`

## Comandos

| Comando | Qué hace |
|---|---|
| `make setup` | Primera vez: dependencias, `.env`, Postgres y migraciones |
| `make up` | Levanta Postgres y espera el healthcheck |
| `make down` | Detiene Postgres; los datos quedan en el volumen |
| `make run` | Servidor de desarrollo (levanta la base) |
| `make test` | Pytest (levanta la base) |
| `make migrate` | Migraciones (levanta la base) |
| `make check` | ruff + formato + mypy + pytest (lo mismo que CI) |
| `make deploy-check` | `check --deploy` con settings de producción y el `.env` |
| `make secret` | Genera una `SECRET_KEY` |
| `make fix` | Auto-corrige lint y formato |
| `make mypy` | Solo tipos |

## Estructura del repo

```text
rit-website/
├── apps/
│   ├── home/                     # Páginas públicas: 8 Page models + 44 bloques
│   │   ├── models.py             # 8 tipos de página + EventPopup (snippet)
│   │   ├── blocks.py             # 29 de nivel superior + 15 anidados
│   │   ├── templates/home/       # 8 templates de página + blocks/ (30 archivos)
│   │   ├── static/css/           # CSS específico de home
│   │   └── migrations/           # Esquema + seed del contenido
│   ├── common/                   # SiteSettings/FooterSettings, SEO, middleware
│   ├── search/                   # Búsqueda del sitio
│   └── users/                    # User custom (AUTH_USER_MODEL = "users.User")
├── config/
│   ├── settings/                 # base · dev · production · test
│   ├── templates/                # base.html + partials (header, footer, popup)
│   ├── static/                   # CSS (tokens) + JS + vendor/gsap
│   ├── context_processors.py     # NAV, footer, SEO y popup globales
│   └── urls.py                   # Admin + i18n_patterns + robots/sitemap
├── docs/
│   ├── adr/0001-estructura-de-apps.md
│   └── mapa-de-contenido.md
├── tests/                        # Smoke tests y SEO
├── .github/workflows/ci.yml      # CI
├── compose.yaml                  # PostgreSQL 16 (host 5433)
├── Makefile                      # Targets de calidad y migración
└── pyproject.toml                # Dependencias + config ruff/mypy/pytest
```

## Páginas

Hay **8 modelos de página** y **27 instancias seed**. La URL mostrada es la versión en español; las rutas usan prefijo de idioma (`/es/` o `/en/` cuando existe traducción).

| Modelo | Template | URL aproximada | Instancias |
|---|---|---|---|
| `HomePage` | `home/home_page.html` | `/es/` | 1 |
| `NosotrosPage` | `home/nosotros_page.html` | `/es/nosotros/` | 1 |
| `ContactoPage` | `home/contacto_page.html` | `/es/contacto/` | 1 |
| `SolucionesIndexPage` | `home/soluciones_index.html` | `/es/soluciones/` | 1 |
| `SolucionPage` | `home/solucion_page.html` | `/es/soluciones/<slug>/` | 5 |
| `SeccionIndexPage` | `home/seccion_index.html` | `/es/<seccion>/` | 4 |
| `InteriorPage` | `home/interior_page.html` | `/es/<seccion>/<slug>/` | 11 |
| `PoliticaPage` | `home/politica_page.html` | `/es/politicas/<slug>/` | 3 |

`SeccionIndexPage` sirve cuatro índices: `/productos/`, `/servicios/`, `/consultoria/` y `/politicas/`. El detalle de cada página y de los 44 bloques está en el [mapa de contenido](docs/mapa-de-contenido.md).

## Front: JS y CSS

**No hay "cero JavaScript".** El proyecto usa JS vanilla donde el CSS no alcanza, sin framework, y degrada sin JS:

- **Global** (`config/templates/base.html`): `hero-ascii-rings.js` (canvas), `event-popup.js` (`<dialog>` nativo) y `popup-gallery.js`.
- **Home** (`home_page.html`): `hero-slider.js`, `fan-carousel.js`, `carousel.js`, `cases-shelf.js` y `title-reveal.js`.
- **GSAP**: vendorizado en `config/static/vendor/gsap/`, cargado una sola vez por `gsap-loader.js`. Solo lo consumen `cases-shelf.js` y `title-reveal.js`, ambos para animaciones atadas al scroll.
- **CSS**: `tokens.css` (marca), `base.css`, `components.css`, `animations.css` y `popup.css` son globales; `home.css` y `pages.css` se cargan por tipo de página; `fan-carousel.css` y `motion.css` solo en Home.

Sin JS, el hero muestra el primer slide, los carruseles quedan como scroll horizontal y el popup no aparece: no se rompe nada.

## Arquitectura y decisiones

- **CMS sobre Django**: el contenido es dato en la base (páginas Wagtail + StreamField), no HTML hardcodeado. El front renderiza lo que el cliente edita en el admin.
- **Una app para las páginas públicas**: `apps/home` concentra los 8 tipos de página y los 44 bloques mientras compartan equipo, árbol y deploy. El porqué, las alternativas descartadas y la deuda aceptada están en el [ADR 0001](docs/adr/0001-estructura-de-apps.md).
- **Apps con una responsabilidad** bajo `apps/`: `home` (páginas/contenido), `users` (identidad), `common` (ajustes globales, SEO, middleware), `search` (búsqueda).
- **Configuración 12-factor**: settings por entorno (`base`/`dev`/`production`/`test`) y secretos desde variables de entorno. `DATABASE_URL` es obligatoria: no hay fallback a sqlite.
- **i18n es/en**: `LANGUAGE_CODE="es"`, `LocaleMiddleware`, `i18n_patterns` y `simple_translation` para traducir páginas desde el admin.
- **User custom** (`apps.users.User` heredando `AbstractUser`): se define antes de la primera migración; después es casi imposible cambiarlo.
- **Bloques con template explícito**: cada bloque declara su template en `Meta`; la auto-detección de Wagtail no resuelve con el paquete anidado `apps/`.
- **Chrome global**: header y footer en `config/templates/partials/`; el popup de evento se expone por context processor y se incluye en `base.html`.

### Mapa de dependencias

Cómo se conectan las piezas que ya existen. Se genera desde el grafo de imports
(gitdiagram) y se mantiene como texto: si cambia una dependencia, cambia el diff.

```mermaid
flowchart TD

subgraph group_content_pages["CMS content and pages"]
  node_home_page_models["Eight page models<br/>[models.py]"]
  node_home_stream_blocks["StreamField content blocks<br/>[blocks.py]"]
  node_site_settings_models["Site and footer settings<br/>[models.py]"]
end

subgraph group_global_site["Global chrome, SEO and theme"]
  node_global_context["Global context processors"]
  node_site_navigation["Navigation and footer builder<br/>[navigation.py]"]
  node_seo_core["SEO schema builders<br/>[seo.py]"]
  node_seo_template_tag["JSON-LD template tag<br/>[seo.py]"]
  node_theme_logic["Theme cookie logic<br/>[theme.py]"]
  node_common_views["Robots and theme views<br/>[views.py]"]
end

subgraph group_routing_search["Routing and search"]
  node_url_routing["URL and i18n routing<br/>[urls.py]"]
  node_search_view["Site search view<br/>[views.py]"]
end

subgraph group_frontend_runtime["Frontend enhancements"]
  node_vanilla_js["Vanilla JS interactions"]
  node_gsap_loader["GSAP scroll animations<br/>[gsap-loader.js]"]
end

subgraph group_platform_config["Platform configuration"]
  node_base_settings["Base Django settings<br/>[base.py]"]
  node_production_settings["Production hardening settings<br/>[production.py]"]
  node_seo_middleware["SEO headers middleware<br/>[middleware.py]"]
  node_custom_user["Custom user model<br/>[models.py]"]
end

node_site_visitor(("Site visitor"))
node_content_editor(("Content editor"))
node_wagtail_admin["Wagtail admin"]
node_postgres_db[("PostgreSQL database")]

node_site_visitor -->|"requests localized pages"| node_url_routing
node_url_routing -->|"routes search requests"| node_search_view
node_url_routing -->|"routes robots and theme"| node_common_views
node_url_routing -.->|"serves Wagtail pages"| node_home_page_models
node_content_editor -->|"edits content"| node_wagtail_admin
node_wagtail_admin -->|"manages pages and blocks"| node_home_page_models
node_wagtail_admin -.->|"edits global settings"| node_site_settings_models
node_home_page_models -->|"composes StreamField body"| node_home_stream_blocks
node_home_page_models -.->|"stores page content"| node_postgres_db
node_global_context -->|"builds menu and footer"| node_site_navigation
node_global_context -->|"derives theme state"| node_theme_logic
node_global_context -->|"reads active event popup"| node_home_page_models
node_site_navigation -->|"reads live page tree"| node_postgres_db
node_seo_template_tag -->|"calls schema builders"| node_seo_core
node_common_views -->|"uses theme helpers"| node_theme_logic
node_search_view -->|"searches live pages"| node_postgres_db
node_production_settings -->|"inherits base settings"| node_base_settings
node_base_settings -->|"registers context processors"| node_global_context
node_base_settings -->|"registers middleware"| node_seo_middleware
node_base_settings -->|"sets AUTH_USER_MODEL"| node_custom_user
node_gsap_loader -.->|"loads scroll animation libraries"| node_vanilla_js
node_site_visitor -.->|"interacts with enhancements"| node_vanilla_js

classDef toneNeutral fill:#f8fafc,stroke:#334155,stroke-width:1.5px,color:#0f172a
classDef toneBlue fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#172554
classDef toneAmber fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#78350f
classDef toneMint fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d
classDef toneRose fill:#ffe4e6,stroke:#e11d48,stroke-width:1.5px,color:#881337
classDef toneIndigo fill:#e0e7ff,stroke:#4f46e5,stroke-width:1.5px,color:#312e81
classDef toneTeal fill:#ccfbf1,stroke:#0f766e,stroke-width:1.5px,color:#134e4a
class node_home_page_models,node_home_stream_blocks,node_site_settings_models toneBlue
class node_global_context,node_site_navigation,node_seo_core,node_seo_template_tag,node_theme_logic,node_common_views,node_postgres_db toneAmber
class node_url_routing,node_search_view toneMint
class node_vanilla_js,node_gsap_loader toneRose
class node_base_settings,node_production_settings,node_seo_middleware,node_custom_user,node_site_visitor,node_content_editor,node_wagtail_admin toneIndigo
```

Los nodos con `[archivo.py]` son el punto de entrada real; los que no lo tienen
son capas de `config/` o `apps/common/` sin archivo único.

### Contenido editable (para el cliente)

1. Entrar a `/admin/` → **Páginas**.
2. La Home se compone de **bloques** (hero, servicios, casos…): agregar, editar, reordenar o eliminar secciones.
3. **Imágenes** y documentos se gestionan en la librería de Wagtail y se referencian desde los bloques.
4. **Traducción**: cada página tiene su versión por locale (menú Locales / botón *Translate*).
5. **Ajustes globales**: nombre del sitio, preloader, datos del footer y popup de evento se editan en **Settings**.

### Cómo agregar una página nueva (dev)

1. Definir el modelo en `apps/home/models.py` (extiende `Page`) o reutilizar uno de los 8 existentes.
2. Crear su template en `apps/home/templates/home/` y, si lleva secciones nuevas, el bloque en `apps/home/blocks.py`.
3. `uv run python manage.py makemigrations` + `uv run python manage.py migrate`.
4. Crear la página desde el admin.
5. Si debe aparecer en el menú, marcala con **Mostrar en menú** (`show_in_menus`) en la pestaña *Publicación*. El menú y el footer salen del árbol (`apps/common/navigation.py`): el orden es el del árbol, no hay lista hardcodeada.

## Estado del proyecto

- ✅ Home con StreamField + contenido seed (mockup V1), editable desde el admin
- ✅ Nosotros, Contacto y 5 páginas de Soluciones
- ✅ Índices y páginas de Productos (3), Servicios (4) y Consultoría (4)
- ✅ Índice y 3 páginas de Políticas
- ✅ i18n es/en · redirects 301 · user custom · CI configurado · tooling de calidad
- ✅ SEO por entorno: `robots.txt` dinámico, sitemap, canonical, Open Graph y JSON-LD
- ✅ Popup de evento global (una vez por sesión, `?popup=1` para diseñar)
- ✅ Menú y footer desde el árbol de páginas (`show_in_menus` + orden del árbol; D-05)
- ✅ Suite de tests sobre settings dedicados: 68 tests, cada Page model y cada bloque de Solución renderizado (D-07)
- 🔜 Formulario de contacto funcional y newsletter: hoy son maqueta; el formulario del footer apunta a `/newsletter`, que no existe como ruta
- 🔜 Deploy: Docker + gunicorn + Postgres en VPS; media en Cloudflare R2 (decisión en curso)
- 🔜 Fase 1: partir `blocks.py` por dominio; fase 2: mover `EventPopup` a `common`
- 🔜 Limpieza de estáticos huérfanos (`config.css`, `config.js`, `hero-ascii.js`; `welcome_page.css` ya no existe)

## Variables de entorno

| Variable | Descripción | Dev | Prod |
|---|---|---|---|
| `DJANGO_SECRET_KEY` | Secreto de Django (generar con `get_random_secret_key`) | Default inseguro | **Requerida** |
| `DJANGO_DEBUG` | `True` en dev, `False` en producción | `True` | `False` |
| `DJANGO_ALLOWED_HOSTS` | Hosts permitidos, separados por coma | `*` | **Requerida** |
| `DATABASE_URL` | Conexión Postgres (ej. `postgres://rit:rit@localhost:5433/rit_website`) | **Requerida** | **Requerida** |
| `WAGTAILADMIN_BASE_URL` | URL base para links absolutos del admin | `http://localhost:8000` | `https://ritenterprise.com.co` |
| `DJANGO_SERVE_MEDIA` | Django sirve `/media/` (staging sin nginx) | `False` | `False` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Orígenes CSRF detrás de proxy, separados por coma | Vacío | URLs públicas |
| `SEO_INDEXABLE` | Habilita indexación, sitemap y `robots.txt` permisivo | `False` | `True` |
| `SITE_URL` | URL pública canónica (canonical, hreflang, OG, JSON-LD) | `http://localhost:8000` | `https://ritenterprise.com.co` |
| `POSTGRES_PASSWORD` | Contraseña del contenedor Postgres de `compose.yaml` | `rit` | La del servidor |

## Calidad y testing

```bash
make check   # ruff + formato + mypy + pytest (lo mismo que corre en CI)
make fix     # auto-corrige lint y formato
make test    # solo pytest
make mypy    # solo tipos
```

| Herramienta | Qué valida |
|---|---|
| ruff | Lint (line-length 100) + formato + orden de imports |
| mypy | Tipos estrictos con django-stubs (el código de `apps/` está tipeado) |
| pytest | Comportamiento con una base Postgres real de prueba |
| `makemigrations --check` (CI) | Que ningún modelo se quede sin migración |

Los tests corren contra una test DB en tu Postgres local: `docker compose ps` debe mostrar el contenedor `healthy`.

La suite corre con `config.settings.test` (`DEBUG=False`, `ALLOWED_HOSTS` fijos, hasher rápido y `MEDIA_ROOT` temporal), no con los settings de desarrollo. `tests/test_test_settings.py` falla si alguien vuelve a apuntar pytest a `dev`.

## CI (GitHub Actions)

En cada push a `main` y en cada PR: `uv sync --frozen` → ruff → mypy → `makemigrations --check` → pytest contra un servicio Postgres efímero.

## Documentación

- [ADR 0001 — Estructura de apps, templates y chrome global](docs/adr/0001-estructura-de-apps.md)
- [Mapa de contenido — 8 tipos de página y 44 bloques](docs/mapa-de-contenido.md)

Para cambios de estructura, primero se actualiza el ADR y el mapa; después se toca el código.
