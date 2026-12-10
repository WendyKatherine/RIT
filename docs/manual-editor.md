# Manual del editor — RIT Enterprise Solutions S.A.S

> Para quien publica contenido en el sitio. No requiere conocimientos de código.
> Admin: `/admin/` · Si no puedes entrar, pide que te creen un usuario.

## 1. Cómo está armado el sitio

El contenido vive en un **árbol de páginas**. Ese árbol define dos cosas:

1. **Las URLs**: cada página vive en `/es/<padre>/<hija>/`.
2. **El menú y el footer**: ya no están escritos en el código. Salen del árbol.

Reglas del árbol:

- Una página **con hijas** aparece como columna en el footer y como desplegable en el menú.
- Una página **sin hijas** aparece como enlace directo.
- **Mostrar en menús** (pestaña *Promoción*) decide si la página aparece o no.
- El **orden** es el orden del árbol: se cambia arrastrando en *Páginas*.

## 2. Crear una página

1. *Páginas* → elegí el padre → **+ Añadir página hija**.
2. Elegí el tipo (Solución, Producto, Servicio, Consultoría, Política…).
3. Completá título, contenido y SEO.
4. **Vista previa** antes de publicar.
5. **Publicar** o **Guardar borrador**.

El **slug** define la URL. Si lo cambiás después de publicar, Wagtail crea una redirección automática desde la URL vieja; igual conviene avisar, porque los enlaces externos pueden apuntar al anterior.

## 3. Menú y footer

| Quiero… | Qué hacer |
|---|---|
| Que una página aparezca en el menú | *Promoción* → **Mostrar en menús** |
| Que desaparezca sin borrarla | Desmarcar **Mostrar en menús** |
| Cambiar el orden del menú | Arrastrar la página en *Páginas* |
| Agregar un ítem al desplegable | Crear la página como **hija** de esa sección |
| Agregar un enlace legal al footer | Crear la página como **hija** de *Políticas* |
| Cambiar la columna Compañía | Son las páginas de primer nivel sin hijas (Inicio, Nosotros, Contacto) |

Si un ítem no aparece, lo primero es revisar **Mostrar en menús** y que esté **publicado**.

## 4. La Home

La Home es una página con **secciones** que se editan una por una y se pueden reordenar arrastrando:

- **Hero**: slides con imagen de fondo, textos y CTAs. `autoplay_seconds` controla el tiempo entre slides; **0 desactiva** el autoplay.
- **Marquee**: logos de marcas.
- **Nosotros / Servicios / Aliados / Resultados / Casos / Contacto**.

En **Resultados** hay una imagen 4:5 editable. Subila al menos 800×1000 y escribí el **texto alternativo** describiendo la escena ("equipo frente a pantallas de monitoreo"). El recorte es al centro: si el sujeto está en un borde, se pierde.

## 5. Imágenes

1. *Imágenes* → **Añadir imagen**.
2. Siempre completar **texto alternativo**. No es decorativo: es lo que lee un lector de pantalla.
3. Las imágenes se recortan según el lugar: hero 16:9, tarjetas de caso 16:9, resultados 4:5.
4. Para el hero, subir al menos 1600×900.

## 6. Configuración global

*Configuración*:

| Sección | Qué controla |
|---|---|
| **Sitio** | Nombre del sitio y preloader |
| **Footer** | Tagline, teléfono, email, dirección, Facebook, LinkedIn |
| **Event popup** (Fragmentos) | Popup de evento: banners y si está activo |

El popup se muestra **una vez por sesión**; si está inactivo, no aparece.

## 7. Usuarios y permisos

Para sumar a alguien sin darle control total:

1. *Configuración* → **Grupos** → **Añadir grupo**: "Editores".
2. Permisos: **Páginas** (añadir, editar, publicar), **Imágenes** (añadir, editar), **Documentos** (añadir, editar).
3. **No** dar acceso a Configuración, Usuarios ni Sitios.
4. Crear el usuario y asignarlo al grupo.

**Pendiente de entrega:** cuando el cliente envíe los correos, crear el grupo y asignar a cada persona.

El superusuario queda para quien administra la infraestructura.

## 8. Problemas frecuentes

| Síntoma | Causa probable |
|---|---|
| Un ítem no aparece en el menú | Falta **Mostrar en menús** o está en borrador |
| El orden no es el esperado | Arrastrar en *Páginas*; el menú sigue ese orden |
| Un enlace legal no está | La página no es hija de *Políticas* |
| Una imagen se ve recortada | El lugar recorta a una proporción fija; elegir otra foto |
| La URL vieja da 404 | Revisar *Configuración → Redirecciones* |
| Un cambio no se ve | Verificar que esté **publicado**, no solo guardado |

## 9. Lo que no se toca desde el admin

- **Sitios** (hostname y página raíz): un cambio mal hecho tumba el sitio.
- **Usuarios y grupos**: salvo para sumar editores, con el criterio de la sección 7.
- **Código, despliegues y servidores**: fuera del CMS.
- **Sitios y Workflows** no aparecen en Configuración: los administra el equipo técnico. Si necesitás un cambio ahí, pedilo.

Si algo de esto necesita un cambio, se pide a quien mantiene el proyecto.
