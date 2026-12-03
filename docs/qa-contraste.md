# QA de contraste — tema claro/oscuro

> Medición del 2026-12-03 sobre los tokens. Falta la pasada renderizada en staging.
> Referencia: WCAG 2.2, criterios 1.4.3 (texto) y 1.4.11 (componentes).

## Umbrales

| Qué | Mínimo |
|---|---|
| Texto normal (< 24 px, o < 18.66 px en negrita) | **4.5:1** |
| Texto grande (≥ 24 px, o ≥ 18.66 px bold) | 3:1 |
| Bordes de controles, iconos con información, foco | **3:1** |

**Exentos:** logotipos y marcas, texto decorativo, componentes deshabilitados, bordes que son solo decoración (no delimitan un control).

## Medido sobre tokens (sin navegador)

| Par | Ratio | Veredicto |
|---|---|---|
| claro: fg sobre blanco | 17.24 | ✅ |
| claro: muted sobre blanco | 5.50 | ✅ |
| claro: muted sobre cloud | 4.94 | ✅ |
| claro: rojo sobre blanco | 4.88 | ✅ |
| claro: azul sobre blanco (links) | 5.71 | ✅ |
| oscuro: fg sobre bg | 15.48 | ✅ |
| oscuro: muted sobre bg | 8.70 | ✅ |
| oscuro: blanco sobre navy-800 | 14.42 | ✅ |
| flash success | 7.36 | ✅ |
| flash error | 8.58 | ✅ |
| botón: blanco sobre extremo rojo | 4.88 | ✅ (límite) |
| label de formulario 60 % | 5.15 | ✅ |
| footer cuerpo 60 % | 6.06 | ✅ |
| footer links 80 % | 9.93 | ✅ |
| nav 72 % | 9.30 | ✅ |
| **badge--red: rojo sobre red-soft** | **4.27** | ❌ |
| **placeholder 40 %** | **2.91** | ❌ |
| **contact key 50 %** | **4.08** | ❌ |
| **footer bottom 45 %** | **3.96** | ❌ |
| **borde de input 15 %** | **1.54** | ❌ (UI 3:1) |
| **borde ghost azul sobre navy-800** | **2.53** | ❌ (UI 3:1) |
| rojo sobre navy-900 (gráfico) | 3.53 | ⚠️ pasa 3:1, falla 4.5 como texto |
| rojo sobre navy-800 (gráfico) | 2.95 | ⚠️ revisar dónde se usa |
| `--line` sobre blanco | 1.23 | ➖ decorativo, exento |
| partner-pill 55 % | 2.26 / 3.19 | ➖ logotipo, exento |

## Correcciones propuestas

| Hallazgo | Cambio | Nuevo ratio |
|---|---|---|
| badge--red | rojo → `--red-dark` (#b0050f) | 6.40 |
| placeholder | 40 % → 60 % | 4.61 |
| contact key | 50 % → 60 % | 5.15 |
| footer bottom | 45 % → 55 % | 5.33 |
| borde de input | 15 % → 45 % | 3.58 |
| borde ghost | `--blue` → `--blue-light` (#1e86c9) | 3.65 |


## Aplicado (2026-12-03)

La auditoría de axe sobre Home se hizo en **tema oscuro** (el fondo medido era #001b3a). Eso explica que `.case-tag` y `.case-link` fallen ahí y no en claro: en claro la tarjeta es blanca.

16 incidencias → **5 causas raíz**:

| Causa | Elementos | Antes | Ahora |
|---|---|---|---|
| `#nav-toggle` focusable con `aria-hidden` | 1 | — | sin `aria-hidden`; oculto en desktop; foco visible sobre el burger |
| `.badge--red` | 2 | 4.27 | 6.40 (`--red-dark`) |
| `.case-tag` | 4 | 2.95 | 5.71 (`--accent` oscuro) |
| `.case-link` | 4 | 2.52 | 5.50 (`--link` oscuro) |
| `.footer-bottom` + links | 5 | 3.96 | 5.33 (55 %) |

Además, casos que Home no muestra pero Contacto sí:

- placeholder: 2.91 → 4.61 (60 %)
- contact key: 4.08 → 5.15 (60 %)
- borde de input: 1.54 → 3.58 (45 %)
- borde ghost: 2.53 → 3.65 (`--blue-light`)

**Regresión corregida:** la migración a tokens había roto 15 declaraciones `border` (`border1px solid` sin dos puntos y sin punto y coma) en `components`, `pages` y `home`. Las tarjetas y los controles quedaban sin borde; el navegador ignora la declaración inválida. Restauradas.

## Pendiente

- Re-correr axe en **ambos** temas y en las 8 páginas.
- `.footer-social a` conserva el borde al 15 %: el icono identifica el control, el borde es decorativo. Si se quiere medir, el icono ya pasa.

## Pasada renderizada (pendiente)

Esto es lo que el cálculo no puede ver: gradientes, imágenes detrás de texto, opacidad y `system`.

Por **tipo de página** (8 modelos) × **2 temas**:

| Página | Claro (axe) | Oscuro (axe) | Manual | Veredicto |
|---|---|---|---|---|
| Home | | | | |
| Solución | | | | |
| Producto | | | | |
| Servicio | | | | |
| Consultoría | | | | |
| Nosotros | | | | |
| Contacto | | | | |
| Política | | | | |
| 404 | | | | |

**Manual, en cada una:** hero sobre imagen, botón (extremo rojo del gradiente), formulario, menú desplegable, popup de evento, footer, y el toggle en los tres estados.

## Procedimiento

1. Abrir staging en Chrome.
2. DevTools → inspeccionar el texto → Styles → clic en el cuadro de color. El selector muestra **Contrast ratio** y los badges AA/AAA.
3. Para bordes e iconos, el mismo selector sirve: comparar contra 3:1.
4. En gradientes o imágenes, medir el **peor punto** detrás del texto, no el promedio.
5. Instalar **axe DevTools** (gratis) y correr el análisis por página y tema. Exporta los violaciones con selector y ratio: eso es lo que se pega en la tabla.

## Cómo reportar un hallazgo

Página + tema + selector + ratio medido + qué se esperaba. Ejemplo:

`/es/contacto/ · oscuro · .form-card ::placeholder · 2.91:1 · esperado 4.5:1`

Con eso se corrige el token, no el componente. Si se corrige el componente, el siguiente bloque nace con el mismo problema.
