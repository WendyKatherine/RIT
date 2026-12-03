# UI pendiente — tema y chrome

> Abierto el 2026-11-27, después del merge de `feat/theme-toggle`.
> Tres hallazgos del QA visual. El tercero es el que decide la arquitectura.

## 1. Los iconos del toggle están vacíos (BLOCKER visual)

`partials/header.html` tiene dos `<svg>` con `...` como contenido. No es un icono roto: no hay icono.

Fuente: **Lucide** (ISC), `sun` y `moon`. Se copian inline, sin descargar archivos.

- El sol lleva `class="theme-toggle__icon--light"` (visible en claro).
- La luna lleva `class="theme-toggle__icon--dark"` (visible en oscuro).
- Ambos: `viewBox="0 0 24 24"`, `fill="none"`, `stroke="currentColor"`, `stroke-width="2"`, `aria-hidden="true"`.
- El tamaño lo pone el CSS (`18px`), no los atributos.

**Aceptación:** se ve un sol en claro, una luna en oscuro y un medio círculo en `system`; ninguno lleva `alt` porque son decorativos y el nombre accesible lo da el `aria-label` del botón.

**Estado:** resuelto (2026-12-03). Tres SVG inline, visibilidad por estado y el bug de especificidad corregido.

## 2. `scroll-behavior: smooth` es global (MAJOR)

`base.css` tiene `html { scroll-behavior: smooth; }`. Eso no solo afecta a los anclas: también a la restauración de scroll tras una navegación. Si la persona está scrolleada y cambia el tema, el navegador recarga, restaura la posición **animando** el salto. Se percibe como un tirón.

**Aceptación:** el scroll se restaura instantáneo. Si se quiere suavidad en anclas, se aplica solo al destino del ancla, no al documento entero.

**Estado:** resuelto (2026-12-03). `html { scroll-behavior: auto }` con el motivo comentado.

## 3. El cambio de tema recarga la página (MAJOR / decisión)

El toggle es un `form` POST. Funciona y es accesible sin JS, pero cada clic **navega**: el documento se destruye y se reconstruye. Consecuencias:

- Las animaciones GSAP se reinician (título, hero, marquee).
- Las fuentes se vuelven a pedir: aparece el texto con la fallback y luego cambia (FOUT).
- El scroll se restaura (y hoy además animado, ver punto 2).
- El tab muestra el spinner: el "segundo pensando".

**Nada de eso es un bug del CSS.** Es el costo de una navegación completa. Dos caminos:

### A. Aceptar la recarga
Costo cero. Se mitiga el punto 2 y se acepta el reparseo. Sirve si el cliente prioriza "sin JS" por encima de la sensación de fluidez.

### B. Mejora progresiva con fetch (recomendado)
El formulario sigue funcionando sin JS; con JS, se intercepta y no hay navegación.

Contrato:

1. El JS hace `preventDefault`, envía el mismo POST con `FormData` (incluye el token CSRF) y la cabecera `X-Requested-With: fetch`.
2. La vista detecta esa cabecera y, en vez del 302, devuelve **204** con un JSON: `theme`, `next_theme`, `label`.
3. El JS actualiza `document.documentElement.dataset.theme`, el `action` del form, el `aria-label` y el `title`. Sin recarga.
4. Si la respuesta no es 2xx, hace `form.submit()`: degrada al camino de siempre.

Por qué el servidor devuelve el siguiente estado: el ciclo y las etiquetas viven en `theme.py`. Duplicarlos en JS crea dos fuentes de verdad y el error clásico de "el botón dice una cosa y guarda otra".

**Aceptación:**
- Un clic no genera navegación de documento (Performance: sin entrada `document`).
- El scroll no se mueve.
- El icono y el `aria-label` cambian en el acto.
- Con JS desactivado, el formulario sigue funcionando.
- Un fallo de red deja el sitio usable.

**Estado:** implementado (2026-12-03). El endpoint responde JSON con `X-Requested-With: fetch`; el formulario sigue funcionando sin JS.

## 4. Medir el "segundo"

Antes de tocar nada, con DevTools abierto:

1. Network → marcar **Preserve log** y **Disable cache** una vez.
2. Clic en el toggle.
3. Mirar quién tarda: el documento, `fonts.googleapis.com` o las imágenes del hero.

- Si tarda el **documento**: es render del servidor. Revisar la query del popup (D-09) y el tamaño de la home.
- Si tardan las **fuentes**: self-host de Titillium. Elimina la petición externa, el FOUT y una dependencia de terceros. Es la mejor relación costo/beneficio del backlog.
- Si tardan las **imágenes**: faltan dimensiones o formatos modernos.

Sin esta medición, cualquier "optimización" es una apuesta.

## 5. Deuda visual conocida (no bloquea)

- Logo: arriba en blanco por filtro CSS; falta `logo-rit-white.png` (transparente) para quitarlo. La barra sólida ya es blanca fija, así que el logo a color se lee.
- Contraste pendiente de medir en: rojo sobre navy, `partner-pill` al 55 % y `flash--success/error`.
- QA de las 8 páginas × 2 temas sin firmar.
- `500.html` no extiende `base.html`: no recibe `data-theme` ni el chrome del sitio. No bloquea el tema, pero es una inconsistencia visible en errores.
