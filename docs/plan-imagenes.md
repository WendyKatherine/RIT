# Plan de imágenes — contenido visual

> Objetivo: que el sitio deje de verse vacío sin convertirlo en un collage de stock.
> Estado: propuesta. No se implementó nada todavía.

## Principio

En un sitio B2B de infraestructura y ciberseguridad, **una foto de stock de gente sonriendo en una oficina resta credibilidad**. Lo que funciona es:

1. **Equipo real** en su entorno (NOC, rack, sala de reuniones).
2. **Detalles de operación**: manos en un rack, cables, pantallas de monitoreo.
3. **Ambientes amplios** sin caras: pasillo de data center, oficina de noche.

Regla: si no hay foto real, se elige una **ambiental sin rostros** antes que una sonrisa de banco de imágenes. Y todas pasan por el mismo tratamiento de color para que parezcan de la misma sesión.

## Estado actual

Solo **3 de 44 bloques** aceptan imagen desde el CMS:

| Bloque | Imagen |
|---|---|
| `HeroSlideBlock` | una por slide |
| `CaseBlock` | una por caso |
| `BrandItemBlock` | logo de marca |

Todo lo demás necesita un campo nuevo (modelo + migración + template + panel).

## Dónde ponerlas, por prioridad

| # | Sección | Qué imagen | Aspecto | Dónde | ¿Campo nuevo? |
|---|---|---|---|---|---|
| 1 | Hero | Equipo en NOC o pasillo de data center | 16:9 (1600×900) | slide de fondo, con el scrim actual | No |
| 2 | Casos | Entorno del proyecto (banco, clínica, planta) | 16:9 (900×506) | tarjeta | No |
| 3 | Nosotros | Equipo real, plano medio | 4:5 | columna al lado del texto | **Sí** |
| 4 | Contacto | Recepción u oficina, plano amplio | 16:9 | banda antes del footer o al lado del form | **Sí** |
| 5 | Stats | Sala de monitoreo, muy oscurecida | 21:9 | fondo de la sección | **Sí** |
| 6 | CTA final | Detalle de operación (cables, luces) | 21:9 | fondo con overlay | **Sí** |
| 7 | Page hero (internas) | Una por familia de servicio | 16:9 | fondo con scrim | **Sí** |
| — | Políticas, aliados, marquee | Sin imágenes | — | — | — |

**Alcance recomendado:** 1 + 2 (ya existen) + 3 y 4 (dos campos nuevos). Con eso el sitio cambia de sensación sin tocar diez modelos.

## Reglas técnicas

- **Formatos:** AVIF/WebP vía renditions de Wagtail; `srcset`; `width`/`height` siempre (CLS en 0).
- **Carga:** `loading="lazy"` en todo menos el LCP del hero; el hero con `fetchpriority="high"` y precarga si es fondo.
- **Peso:** hero ≤ 200 KB a 1600 px; tarjetas ≤ 80 KB a 900 px; bandas ≤ 120 KB.
- **Tratamiento:** overlay navy (`rgba(0,27,58,.55–.85)`) + `saturate(.9) contrast(1.05)` para unificar fuentes distintas.
- **Texto sobre foto:** medir el peor punto; mínimo 4.5:1. El scrim del hero ya está; las bandas necesitan uno propio.
- **Alt:** describe la acción ("ingeniero revisando un rack"), no "imagen" ni "foto de equipo".

## Shot list para el cliente (6–8 fotos)

1. Equipo frente a pantallas de monitoreo, plano amplio.
2. Ingeniero de espaldas trabajando en un rack.
3. Dos personas en una pizarra, sobre el hombro.
4. Recepción/oficina con la marca visible.
5. Detalle: cables, luces de switch, dashboard.
6. Pasillo de data center, sin personas.
7. (Opcional) Reunión con cliente: manos y mesa, sin rostros.

Pedir **originales**, no capturas de WhatsApp. Y confirmar por escrito el derecho de uso y las autorizaciones de imagen de quienes aparezcan.

## Lo que no haría

- Fotos distintas en cada sección con estilos distintos: se nota el collage.
- Stock con personas mirando a cámara en oficinas genéricas.
- Imágenes de fondo detrás de párrafos largos.
- Animarlas: el movimiento compite con el reveal y suma costo.
