from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Developer


class DeveloperDirectoryVisibilityTests(TestCase):
    def make_developer(self, username, **kwargs):
        user = get_user_model().objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="password",
            personal_website=f"https://{username}.example.com",
        )
        defaults = {
            "user": user,
            "title": f"{username} title",
            "description": "Django developer",
            "looking_for_a_job": True,
            "capacity": "FTC",
            "location": "Berlin, Germany",
        }
        defaults.update(kwargs)
        return Developer.objects.create(**defaults)

    def setUp(self):
        # Python CI has no compiled assets; browser/frontend checks cover them.
        bundles = patch("webpack_boilerplate.utils.get_as_tags", return_value=[])
        bundles.start()
        self.addCleanup(bundles.stop)
        self.listed = self.make_developer("listed", title="Senior Django Developer")
        self.hidden = self.make_developer("examdumps", title="Exam dumps advert", hidden_from_directory=True)
        self.not_looking = self.make_developer("busy", title="Not looking", looking_for_a_job=False)

    def test_listed_queryset_excludes_hidden_and_not_looking(self):
        self.assertEqual(list(Developer.objects.listed()), [self.listed])
        self.assertTrue(self.listed.is_listed)
        self.assertFalse(self.hidden.is_listed)
        self.assertFalse(self.not_looking.is_listed)

    def test_directory_excludes_hidden_profiles(self):
        response = self.client.get(reverse("developers"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Senior Django Developer")
        self.assertNotContains(response, "Exam dumps advert")

    def test_hidden_profile_stays_reachable_but_noindex(self):
        response = self.client.get(self.hidden.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'content="noindex,follow"')

    def test_listed_profile_is_indexable(self):
        response = self.client.get(self.listed.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "noindex")

    def test_personal_website_link_is_marked_ugc(self):
        response = self.client.get(self.listed.get_absolute_url())
        self.assertContains(response, 'rel="ugc nofollow noopener"')

    def test_sitemap_excludes_hidden_profiles(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn(self.listed.get_absolute_url(), body)
        self.assertNotIn(self.hidden.get_absolute_url(), body)
        self.assertNotIn(self.not_looking.get_absolute_url(), body)
