from django.test import override_settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.test import SimpleTestCase
from django.urls import reverse

from .views import PROJECTS


class PortfolioTests(SimpleTestCase):
    def test_public_cv_download(self):
        path = "home/Fareed_Ologundudu_CV.pdf"
        self.assertTrue(finders.find(path))
        self.assertContains(self.client.get(reverse("home")), f'href="{static(path)}" download')

    def test_home_lists_projects_and_their_filters(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Python backend engineering")
        for project in PROJECTS:
            self.assertContains(response, reverse("project_detail", args=[project["id"]]))
            self.assertContains(response, f'data-filter="{project["filter_category"]}"', count=1)

    def test_project_pages_and_optional_demos(self):
        self.assertEqual(len({p["id"] for p in PROJECTS}), len(PROJECTS))
        for project in PROJECTS:
            with self.subTest(project=project["title"]):
                response = self.client.get(reverse("project_detail", args=[project["id"]]))
                self.assertEqual(response.context["project"], project)
                self.assertContains(response, 'class="diagram ')
                if project.get("github"):
                    self.assertContains(response, project["github"], count=1)
                else:
                    self.assertNotContains(response, "github.com")
                if demo := project.get("demo_url"):
                    self.assertNotEqual(demo, project["github"])
                    self.assertContains(response, demo)
                    self.assertContains(response, "Live Demo")
                else:
                    self.assertNotContains(response, "Live Demo")

    def test_each_project_has_its_own_diagram(self):
        names = {p["diagram"] for p in PROJECTS}
        self.assertEqual(len(names), len(PROJECTS))
        response = self.client.get(reverse("home"))
        for name in names:
            self.assertTemplateUsed(response, f"home/diagrams/{name}.html", count=1)

    def test_missing_project(self):
        self.assertEqual(self.client.get("/project/999999/").status_code, 404)

    def test_booking_windows(self):
        for start, end, expected in [
            (540, 600, "Car B"), (630, 660, "Both cars"),
            (660, 720, "Car A"), (540, 720, "Both cars"),
            (630, 630, "Choose an end"), (660, 570, "Choose an end"),
        ]:
            with self.subTest(start=start, end=end):
                response = self.client.get("/project/8/", {"start": start, "end": end})
                if expected.startswith("Car"):
                    self.assertEqual(response.context["available"], [expected])
                else:
                    self.assertContains(response, expected)

    def test_bad_booking_input(self):
        response = self.client.get("/project/8/", {"start": "bad", "end": 900})
        self.assertFalse(response.context["form"].is_valid())
        self.assertNotContains(response, 'role="status"')

    @override_settings(
        SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True,
        SECURE_SSL_REDIRECT=True, SECURE_HSTS_SECONDS=3600,
    )
    def test_https_redirect(self):
        response = self.client.get("/")
        self.assertRedirects(response, "https://testserver/", status_code=301, fetch_redirect_response=False)
