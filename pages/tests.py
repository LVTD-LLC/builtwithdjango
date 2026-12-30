import re
from datetime import timedelta
from html import unescape
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.utils import timezone

from blog.content import Post
from blog.testing import make_post
from jobs.models import Job
from pages.views import HomeView
from projects.models import Like, Project


class HomeViewTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_home_jobs_only_include_recent_approved_jobs(self):
        recent_job = Job.objects.create(
            title="Recent Django role",
            listing_url="https://example.com/jobs/recent",
            company_name="Recent Co",
            approved=True,
            created_datetime=timezone.now() - timedelta(days=2),
        )
        old_job = Job.objects.create(
            title="Old Django role",
            listing_url="https://example.com/jobs/old",
            company_name="Old Co",
            approved=True,
            created_datetime=timezone.now() - timedelta(days=61),
        )
        unapproved_job = Job.objects.create(
            title="Unapproved Django role",
            listing_url="https://example.com/jobs/unapproved",
            company_name="Draft Co",
            approved=False,
            created_datetime=timezone.now(),
        )

        request = self.factory.get("/")
        view = HomeView()
        view.setup(request)

        with patch("pages.views.static", return_value="/static/vendors/images/logo.png"):
            context = view.get_context_data()

        jobs = list(context["jobs"])
        self.assertIn(recent_job, jobs)
        self.assertNotIn(old_job, jobs)
        self.assertNotIn(unapproved_job, jobs)

    def test_home_shows_twelve_projects_and_six_guides(self):
        author = get_user_model().objects.create_user(
            username="guide-author",
            email="guide-author@example.com",
            password="test-pass",
        )
        for index in range(13):
            Project.objects.create(
                title=f"Project {index}",
                url=f"https://example.com/projects/{index}",
                short_description="A Django project worth studying.",
                published=True,
                active=True,
            )
            make_post(
                self,
                title=f"Guide {index}",
                description="A practical Django guide.",
                author=author,
                slug=f"guide-{index}",
                content="Guide content",
                type=Post.TUTORIAL,
                status=Post.PUBLISHED,
            )

        request = self.factory.get("/")
        view = HomeView()
        view.setup(request)

        with patch("pages.views.static", return_value="/static/vendors/images/logo.png"):
            context = view.get_context_data()

        self.assertEqual(len(context["projects"]), 12)
        self.assertEqual(len(context["guides"]), 6)

    def test_home_projects_include_like_metadata(self):
        user = get_user_model().objects.create_user(username="home-liker", email="home-liker@example.com")
        other_user = get_user_model().objects.create_user(username="other-home-liker", email="other@example.com")
        project = Project.objects.create(
            title="Liked Home Project",
            url="https://example.com/home-liked",
            short_description="A liked home project.",
            published=True,
            active=True,
        )
        Like.objects.create(author=user, project=project, like=True)
        Like.objects.create(author=other_user, project=project, like=False)

        request = self.factory.get("/")
        request.user = user
        view = HomeView()
        view.setup(request)

        with patch("pages.views.static", return_value="/static/vendors/images/logo.png"):
            context = view.get_context_data()

        home_project = context["projects"][0]
        self.assertEqual(home_project.like_count, 1)
        self.assertTrue(home_project.user_has_liked)


class RedesignDiscoveryTests(TestCase):
    def setUp(self):
        # Python-only CI deliberately has no compiled frontend manifest.
        # Real asset loading is covered by the frontend build and browser checks.
        bundles = patch("webpack_boilerplate.utils.get_as_tags", return_value=[])
        bundles.start()
        self.addCleanup(bundles.stop)

    def test_home_excludes_spam_and_keeps_secondary_destinations_in_footer(self):
        Project.objects.create(
            title="Hidden spam",
            slug="hidden-spam",
            url="https://spam.example",
            published=True,
            active=True,
            might_be_spam=True,
        )
        response = self.client.get("/")
        html = response.content.decode()
        header = html.split("<header", 1)[1].split("</header>", 1)[0]
        footer = html.split("<footer", 1)[1].split("</footer>", 1)[0]
        self.assertNotContains(response, "Hidden spam")
        self.assertIn('href="/jobs/"', header)
        for path in ("/tools/django-secret/", "/tools/django-password-hash/", "/tools/format-html/", "/podcast/"):
            self.assertNotIn('href="' + path + '"', header)
            self.assertIn('href="' + path + '"', footer)
        self.assertNotContains(response, "Django teams are hiring")

    def test_project_search_is_server_rendered_and_preserves_visibility(self):
        for title, spam in [("Django Maps", False), ("Django Maps Spam", True), ("Other product", False)]:
            Project.objects.create(
                title=title,
                url="https://" + title.lower().replace(" ", "-") + ".example.com",
                published=True,
                active=True,
                might_be_spam=spam,
            )
        response = self.client.get("/projects/", {"q": "Maps"})
        titles = [p.title for p in response.context["page_obj"]]
        self.assertEqual(titles, ["Django Maps"])
        self.assertContains(response, "noindex,follow")

    def test_open_source_discovery_preserves_filter_and_public_boundaries(self):
        for title, is_open_source, published, active, spam in [
            ("Public open source", True, True, True, False),
            ("Other public project", False, True, True, False),
            ("Unpublished source", True, False, True, False),
            ("Inactive source", True, True, False, False),
            ("Spam source", True, True, True, True),
        ]:
            Project.objects.create(
                title=title,
                url="https://" + title.lower().replace(" ", "-") + ".example.com",
                is_open_source=is_open_source,
                published=published,
                active=active,
                might_be_spam=spam,
            )

        response = self.client.get("/projects/")
        self.assertContains(response, 'href="/projects/?is_open_source=true"')
        self.assertContains(response, "Learn from a real Django project")
        self.assertContains(response, ">All projects</option>")

        for value, expected in [
            ("true", {"Public open source"}),
            ("false", {"Other public project"}),
            ("unknown", {"Public open source", "Other public project"}),
        ]:
            with self.subTest(value=value):
                response = self.client.get("/projects/", {"is_open_source": value})
                self.assertEqual({p.title for p in response.context["page_obj"]}, expected)
                self.assertContains(response, "noindex,follow")
                self.assertEqual(response.context["canonical_path"], "/projects/")
                self.assertNotContains(response, 'id="learn-from-projects"')

        # Narrow the current search, rather than silently returning all source projects.
        # A smaller result set must start at page 1, not retain a stale page 2.
        with patch("projects.views.ProjectListView.paginate_by", 1):
            response = self.client.get("/projects/", {"q": "Public", "order_by": "like", "page": 2})
            shortcut = re.search(
                r'href="([^"]+)" data-analytics-event="cta clicked" data-analytics-cta="browse open source"',
                response.content.decode(),
            )
            self.assertIsNotNone(shortcut)
            target = unescape(shortcut.group(1))
            self.assertEqual(
                parse_qs(urlsplit(target).query),
                {"q": ["Public"], "order_by": ["like"], "is_open_source": ["true"]},
            )
            narrowed = self.client.get(target)
            self.assertEqual(narrowed.status_code, 200)
            self.assertEqual([p.title for p in narrowed.context["page_obj"]], ["Public open source"])
            self.assertContains(narrowed, "Show open-source matches")
            self.assertContains(narrowed, "noindex,follow")
            self.assertEqual(narrowed.context["canonical_path"], "/projects/")

    def test_blog_search_and_type_filters_keep_drafts_private(self):
        for title, kind, status in [
            ("Learn Django", Post.TUTORIAL, Post.PUBLISHED),
            ("Django news", Post.ARTICLE, Post.PUBLISHED),
            ("Secret Django", Post.TUTORIAL, Post.DRAFT),
        ]:
            make_post(self, title=title, slug=title.lower().replace(" ", "-"), type=kind, status=status, content="Body")
        response = self.client.get("/blog/", {"q": "Django", "type": Post.TUTORIAL})
        self.assertEqual([p.title for p in response.context["object_list"]], ["Learn Django"])
        self.assertContains(response, "noindex,follow")

    def test_account_recovery_uses_shared_shell(self):
        response = self.client.get("/users/password/reset/")
        self.assertContains(response, "Primary navigation")
        self.assertContains(response, "bw-auth-content")
        self.assertContains(response, "noindex,nofollow")

    def test_search_with_no_results_has_reset_path(self):
        for path in ("/projects/", "/blog/"):
            response = self.client.get(path, {"q": "nonexistent-redesign-test-9876"})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Reset")
            self.assertContains(response, "noindex,follow")


class SponsorshipTests(TestCase):
    @patch("pages.audience.traffic", return_value={"visitors": 2345, "views": 3456})
    @patch("pages.audience.subscribers", return_value={"total": 1234})
    def test_sponsorship_evidence_and_inquiries(self, subscribers, traffic):
        with patch("webpack_boilerplate.utils.get_as_tags", return_value=[]):
            response = self.client.get("/advertize")
        self.assertNotContains(response, "Listmonk")
        for text in ("PostHog", "December 2026", "Confirmed newsletter subscribers", "1,234", "2,345", "3,456"):
            self.assertContains(response, text)
        for placement in ("project", "newsletter", "footer", "job"):
            self.assertContains(response, f"mailto:rasul@builtwithdjango.com?subject=Django%20{placement}")
            self.assertContains(response, f"sponsors/{placement}.jpg")
        self.assertNotContains(response, "CleanShot")
        self.assertNotContains(response, "plausible-v2")

    def test_dashboard_matches_public_export(self):
        import json
        from pages import audience

        insight = {
            "id": 16175646,
            "columns": ["visitors", "pageviews"],
            "result": [[201, 309]],
            "last_refresh": "2026-12-30T12:15:00Z",
        }
        export = json.dumps(json.dumps({"dashboard": {"tiles": [{"insight": insight}]}}))
        with patch("pages.audience.requests.get") as get:
            get.return_value.text = f'<script id="posthog-exported-data" type="application/json">{export}</script>'
            self.assertEqual(audience.traffic()["views"], 309)
            get.return_value.text = "Unavailable"
            with self.assertRaises(ValueError):
                audience.traffic()

    def test_counts_only_confirmed_subscriptions(self):
        from pages import audience

        with self.settings(
            NEWSLETTER_LISTMONK_URL="https://example.com",
            NEWSLETTER_LIST_ID=3,
            NEWSLETTER_API_USER="test",
            NEWSLETTER_API_TOKEN="test",
        ), patch("pages.audience.requests.get") as get:
            get.return_value.json.return_value = {
                "data": {"subscriber_count": 99, "subscriber_statuses": {"confirmed": 42}}
            }
            self.assertEqual(audience.subscribers()["total"], 42)

    def test_failed_refresh_retains_last_snapshot(self):
        from django.core.cache import cache
        from pages import audience

        cache.set("sponsor:v1:example", {"total": 40})

        def unavailable():
            raise ValueError()

        self.assertEqual(audience.snapshot("example", unavailable), {"total": 40})
