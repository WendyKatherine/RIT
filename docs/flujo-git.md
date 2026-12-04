# Flujo de trabajo Git, entornos y despliegues

> Estándar del proyecto RIT. Aplica a todo el equipo (Wendy, Sergio y quien se sume).
> Última actualización: 2026-12-04.

## 1. Entornos

| Entorno | URL | Propósito | Datos | Indexación |
|---|---|---|---|---|
| Local | `http://localhost:8000` | desarrollo diario | local / seed | `noindex` |
| Staging | https://staging.ritenterprise.com | QA, demo, validar migraciones | copia anonimizada | `noindex` + basic auth |
| Producción | https://ritenterprise.com.co | usuarios reales | reales | indexable |

Regla: **lo que se prueba en staging es el mismo commit que se publica en producción**.

## 2. Ramas

```
main ──●──●──●──●──●──► (siempre verde y desplegable)
        \    \    \
         PR   PR   PR    ← ramas cortas: feat/*, fix/*, ci/*, docs/*
```

- Ramas **cortas** (1–3 días) y un solo tema por PR.
- **Nadie pushea directo a `main`**: se entra por Pull Request.
- Antes de mergear: `git fetch origin && git rebase origin/main`.
- Merge con **merge commit** (conserva el historial de cada PR).

## 3. Pull Requests

Checklist mínimo antes de pedir revisión:

- [ ] CI en verde (`Calidad y tests`)
- [ ] Un tema por PR (no mezclar refactor + feature)
- [ ] Si toca modelos → incluye su migración y se probó en staging
- [ ] Si toca plantillas/estáticos → verificado en local y staging
- [ ] Descripción con: qué, por qué, cómo probarlo

## 4. Protección de `main` (una sola vez, requiere admin)

Settings → Branches → regla para `main`:

| Regla | Valor |
|---|---|
| Require a pull request before merging | ✅ |
| Required approvals | 1 |
| Dismiss stale approvals | ✅ |
| Require status checks → `Calidad y tests` | ✅ (strict) |
| Require conversation resolution | ✅ |
| Block force pushes / deletions | ✅ |
| Allow bypass (admins) | ❌ |

## 5. Entornos de GitHub

| Environment | Reviewers | Secrets | Branch policy |
|---|---|---|---|
| `staging` | — (automático) | `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY` de staging | `main` |
| `production` | Wendy + Sergio | secrets de producción | `main` o tags `v*` |

Con `production` + reviewers, cada deploy queda **en espera de aprobación** y se registra en la pestaña **Deployments** del repo.

## 6. Pipeline

```
PR  →  CI (lint, tipos, migraciones, tests)
          │
merge a main
          ▼
Deploy Staging (automático, tras CI en success)
          │
tag vX.Y.Z  (workflow "Release": notas automáticas)
          ▼
Deploy Producción (environment production → aprobación → smoke test 200)
```

### Despliegue manual puntual

Actions → **Deploy Producción** → *Run workflow* → `ref` (por defecto `main`).

### Rollback

```bash
cd /opt/rit
git tag -f prod-$(date +%F) HEAD        # marcar estado actual antes de tocar
git reset --hard <tag-anterior>
export DJANGO_SETTINGS_MODULE=config.settings.production
/root/.local/bin/uv run python manage.py collectstatic --noinput --clear
systemctl restart rit-prod
```

## 7. Releases y trazabilidad

Cada cambio deja cinco huellas:

1. **Commit** (`git log`)
2. **PR** con discusión y revisión
3. **Merge commit** (`git log --first-parent`)
4. **Deployment** (quién aprobó, cuándo, commit, resultado)
5. **Tag de release** + notas generadas

Crear un release: Actions → **Release** → elegir `patch|minor|major` → escribir `SI` → Run.

## 8. Migraciones

- Una migración por PR; si dos ramas crean migraciones, la segunda **rebasea y renumera**.
- Migraciones **compatibles hacia atrás** (expand/contract): agregar columna nullable → backfill → quitar la vieja.
- Siempre probar en staging antes de producción. `makemigrations --check` corre en CI.

## 9. Cómo no pisarse

1. PRs pequeños (<400 líneas) y de un tema.
2. Rebase sobre `main` antes de mergear (no mergear `main` dentro de la rama).
3. `main` siempre verde: si CI falla, se arregla antes de seguir.
4. Feature flags para cambios riesgosos.
5. Draft PR para avisar “estoy tocando X”.
6. `concurrency` en los deploys: nunca dos a la vez.
7. CODEOWNERS: `/.github` y `/docs` → Sergio; `/apps`, `/config`, `/tests` → Wendy.

## 10. Secretos y datos

- Nunca secretos en el repo ni en el chat: van en GitHub Environments.
- Staging con copia **anonimizada**; jamás datos reales de clientes.
- Al salir un miembro del equipo: rotar `VPS_SSH_KEY` y tokens.
