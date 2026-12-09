from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase

from apps.home.models import HomePage


class HomeSetUpTests(WagtailPageTestCase):
    """Tests for basic page structure setup and HomePage creation."""

    def test_root_create(self) -> None:
        root_page = Page.objects.get(pk=1)
        self.assertIsNotNone(root_page)

    def test_homepage_create(self) -> None:
        root_page = Page.objects.get(pk=1)
        homepage = HomePage(title="Home")
        root_page.add_child(instance=homepage)
        self.assertTrue(HomePage.objects.filter(title="Home").exists())


class HomeTests(WagtailPageTestCase):
    """Tests for homepage functionality and rendering."""

    def setUp(self) -> None:
        """Create a homepage instance for testing.

        El client de tests resuelve el host "testserver": el sitio tiene que
        responder a ese host y ser el unico default. Con dos sites default,
        get_site_for_hostname puede caer en el sitio inicial de Wagtail
        (root = Welcome) y la home responde 404 sin que falle el render.
        """
        root_page = Page.get_first_root_node()
        Site.objects.update(is_default_site=False)
        Site.objects.create(
            hostname="testserver",
            port=80,
            site_name="Test site",
            root_page=root_page,
            is_default_site=True,
        )
        self.homepage = HomePage(title="Home", slug="test-home")
        root_page.add_child(instance=self.homepage)
        self.homepage.save_revision().publish()

    def test_homepage_is_renderable(self) -> None:
        self.assertPageIsRenderable(self.homepage)

    def test_homepage_template_used(self) -> None:
        response = self.client.get(self.homepage.url)
        self.assertTemplateUsed(response, "home/home_page.html")
