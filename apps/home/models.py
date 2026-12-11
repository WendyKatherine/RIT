from django.db import models
from wagtail.admin.panels import FieldPanel, HelpPanel, MultiFieldPanel
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from apps.home.blocks import (
    AccordionBlock,
    AlliesBlock,
    BadgesBlock,
    CardsBlock,
    CasesBlock,
    CertificationsBlock,
    ChecklistBlock,
    ContactBlock,
    ContactFormBlock,
    ContactInfoBlock,
    CTABandBlock,
    HeroBlock,
    HighlightBlock,
    IndexListingBlock,
    InteriorStatsBlock,
    MapBlock,
    MarqueeBlock,
    MissionVisionBlock,
    NosotrosBlock,
    PageHeroBlock,
    PartnersBlock,
    QuoteBlock,
    SectorsBlock,
    ServicesBlock,
    ShowcaseBlock,
    SplitBulletsBlock,
    StatsBlock,
    StoryBlock,
    TabsBlock,
    TimelineBlock,
    ValuesBlock,
)


class HomePage(Page):
    """Página de inicio — secciones editables vía StreamField (mockup V1)."""

    body = StreamField(
        [
            ("hero", HeroBlock()),
            ("marquee", MarqueeBlock()),
            ("nosotros", NosotrosBlock()),
            ("certifications", CertificationsBlock()),
            ("services", ServicesBlock()),
            ("partners", PartnersBlock()),
            ("stats", StatsBlock()),
            ("cases", CasesBlock()),
            ("contact", ContactBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [  # noqa: RUF012
        HelpPanel(
            "<p><strong>La Home se edita por secciones.</strong> Cada bloque está "
            "colapsado: abrí el que necesites. El orden del formulario es el orden "
            "de la página.</p><p>Para el resto del sitio, usá el mapa de contenido "
            "del inicio del admin.</p>"
        ),
        *Page.content_panels,
        FieldPanel("body"),
    ]

    max_count = 1

    class Meta:
        verbose_name = "Página de inicio"


class NosotrosPage(Page):
    """Página Nosotros — secciones editables vía StreamField (contenido real RIT)."""

    body = StreamField(
        [
            ("page_hero", PageHeroBlock()),
            ("story", StoryBlock()),
            ("stats", InteriorStatsBlock()),
            ("sectors", SectorsBlock()),
            ("mission_vision", MissionVisionBlock()),
            ("values", ValuesBlock()),
            ("cta", CTABandBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [*Page.content_panels, FieldPanel("body")]  # noqa: RUF012

    max_count = 1

    template = "home/nosotros_page.html"

    class Meta:
        verbose_name = "Página Nosotros"


class ContactoPage(Page):
    """Página Contacto — secciones editables vía StreamField (contenido real RIT)."""

    body = StreamField(
        [
            ("page_hero", PageHeroBlock()),
            ("contact_info", ContactInfoBlock()),
            ("contact_form", ContactFormBlock()),
            ("map", MapBlock()),
            ("cta", CTABandBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [*Page.content_panels, FieldPanel("body")]  # noqa: RUF012

    max_count = 1

    template = "home/contacto_page.html"

    class Meta:
        verbose_name = "Página Contacto"


class SolucionesIndexPage(Page):
    """Índice /soluciones/ — nodo padre (hub) de las páginas de solución."""

    body = StreamField(
        [
            ("index_listing", IndexListingBlock()),
            ("page_hero", PageHeroBlock()),
            ("cta", CTABandBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) - RUF012 es falso positivo aquí
    content_panels = [*Page.content_panels, FieldPanel("body")]  # noqa: RUF012

    max_count = 1

    template = "home/soluciones_index.html"

    class Meta:
        verbose_name = "Índice de Soluciones"


class SolucionPage(Page):
    """Página de solución (hija de /soluciones/) — secciones editables vía StreamField."""

    body = StreamField(
        [
            ("page_hero", PageHeroBlock()),
            ("story", StoryBlock()),
            ("cards", CardsBlock()),
            ("checklist", ChecklistBlock()),
            ("accordion", AccordionBlock()),
            ("highlight", HighlightBlock()),
            ("badges", BadgesBlock()),
            ("allies", AlliesBlock()),
            ("timeline", TimelineBlock()),
            ("split_bullets", SplitBulletsBlock()),
            ("quote", QuoteBlock()),
            ("showcase", ShowcaseBlock()),
            ("cta", CTABandBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [*Page.content_panels, FieldPanel("body")]  # noqa: RUF012

    template = "home/solucion_page.html"

    class Meta:
        verbose_name = "Página de Solución"


class SeccionIndexPage(Page):
    """Índice de sección (/productos/, /servicios/, /consultoria/) — hub con lista de hijos."""

    body = StreamField(
        [
            ("page_hero", PageHeroBlock()),
            ("cta", CTABandBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [*Page.content_panels, FieldPanel("body")]  # noqa: RUF012

    template = "home/seccion_index.html"

    class Meta:
        verbose_name = "Índice de sección"


class InteriorPage(Page):
    """Página interior genérica (Productos / Servicios / Consultoría)."""

    body = StreamField(
        [
            ("page_hero", PageHeroBlock()),
            ("story", StoryBlock()),
            ("cards", CardsBlock()),
            ("tabs", TabsBlock()),
            ("checklist", ChecklistBlock()),
            ("accordion", AccordionBlock()),
            ("highlight", HighlightBlock()),
            ("badges", BadgesBlock()),
            ("allies", AlliesBlock()),
            ("timeline", TimelineBlock()),
            ("split_bullets", SplitBulletsBlock()),
            ("quote", QuoteBlock()),
            ("cta", CTABandBlock()),
        ],
        blank=True,
        use_json_field=True,
    )

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [*Page.content_panels, FieldPanel("body")]  # noqa: RUF012

    template = "home/interior_page.html"

    class Meta:
        verbose_name = "Página interior"


class PoliticaPage(Page):
    """Documento legal (política) — página independiente enlazada desde el footer."""

    codigo = models.CharField(blank=True, max_length=40, verbose_name="Código")
    version_doc = models.CharField(blank=True, max_length=10, verbose_name="Versión")
    fecha_doc = models.CharField(blank=True, max_length=40, verbose_name="Fecha")

    body = RichTextField(blank=True, verbose_name="Contenido")

    # Lista declarativa de Wagtail (config, nunca se muta) — RUF012 es falso positivo aquí
    content_panels = [  # noqa: RUF012
        *Page.content_panels,
        MultiFieldPanel(
            [FieldPanel("codigo"), FieldPanel("version_doc"), FieldPanel("fecha_doc")],
            heading="Documento",
        ),
        FieldPanel("body"),
    ]

    template = "home/politica_page.html"

    class Meta:
        verbose_name = "Página de Política"


class EventPopup(models.Model):
    """Popup de evento — se muestra una vez por sesión."""

    title = models.CharField(max_length=120, verbose_name="Nombre interno")

    is_active = models.BooleanField(default=True)

    banner_1 = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    banner_2 = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    banner_3 = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [  # noqa: RUF012
        FieldPanel("title"),
        FieldPanel(
            "is_active",
            heading="Activo",
            help_text="Desmarcá para ocultar el popup sin borrarlo.",
        ),
        FieldPanel("banner_1"),
        FieldPanel("banner_2"),
        FieldPanel("banner_3"),
    ]

    class Meta:
        verbose_name = "Popup de evento"
        verbose_name_plural = "Popups de evento"


class EventPopupViewSet(SnippetViewSet):
    """Listado del popup con estado visible y filtro por activo."""

    model = EventPopup
    list_display = ("title", "is_active")
    list_filter = ("is_active",)


register_snippet(EventPopupViewSet)
