from datetime import date, datetime, time

from django.contrib import sitemaps
from django.contrib.sitemaps import GenericSitemap
from django.urls import reverse

from blog.content import GUIDE_LINKS_SINCE, posts_featuring_project, published_posts
from developers.models import Developer
from jobs.models import Job
from makers.models import Maker
from podcast.models import Episode
from projects.django_examples import example_for
from projects.django_packages import CHECKED_ON as PACKAGES_CHECKED_ON
from projects.models import Project
from projects.reading_paths import reading_path_for


class StaticViewSitemap(sitemaps.Sitemap):
    """Generate Sitemap for the site"""

    priority = 0.5
    protocol = "https"

    def lastmod(self, item):
        # Content revision dates, not the date the sitemap is requested or built.
        return {
            "home": date(2026, 12, 25),
            "blog": date(2026, 12, 25),
            "generate_django_secret_page": date(2026, 12, 17),
            "django_password_hash": date(2026, 12, 25),
            "projects": date(2026, 12, 31),
            "django_packages": PACKAGES_CHECKED_ON,
            "developers": date(2026, 12, 28),
            "jobs": date(2026, 12, 26),
            "format_html_view": date(2026, 11, 6),
        }.get(item)

    def items(self):
        """Identify items that will be in the Sitemap

        Returns:
            List: urlNames that will be in the Sitemap
        """
        return [
            "home",
            "uses",
            "support",
            "advertize",
            "projects",
            "django_packages",
            "makers",
            "developers",
            "podcast_episodes",
            "blog",
            "jobs",
            "post_job",
            "newsletter_home",
            "generate_django_secret_page",
            "django_password_hash",
            "format_html_view",
        ]

    def location(self, item):
        """Get location for each item in the Sitemap

        Args:
            item (str): Item from the items function

        Returns:
            str: Url for the sitemap item
        """
        return reverse(item)


class CurrentJobSitemap(sitemaps.Sitemap):
    priority = 0.8
    protocol = "https"

    def items(self):
        return Job.objects.filter(approved=True, created_datetime__gte=Job.current_cutoff())

    def lastmod(self, obj):
        return obj.updated_datetime


class BlogSitemap(sitemaps.Sitemap):
    priority = 0.9
    protocol = "https"

    def items(self):
        return published_posts()

    def lastmod(self, obj):
        return obj.modified


class ProjectSitemap(GenericSitemap):
    def lastmod(self, obj):
        modified = super().lastmod(obj)
        if path := reading_path_for(obj):
            modified = max(modified, datetime.combine(path["modified"], time.min, tzinfo=modified.tzinfo))
        if example_for(obj):
            modified = max(modified, datetime.combine(PACKAGES_CHECKED_ON, time.min, tzinfo=modified.tzinfo))
        if guides := posts_featuring_project(obj.slug):
            added = max(max(guide.created for guide in guides), GUIDE_LINKS_SINCE.replace(tzinfo=modified.tzinfo))
            modified = max(modified, added)
        return modified


sitemaps = {
    "static": StaticViewSitemap,
    "blog": BlogSitemap(),
    "projects": ProjectSitemap(
        {
            "queryset": Project.objects.filter(published=True, active=True, might_be_spam=False),
            "date_field": "updated_date",
        },
        priority=0.85,
        protocol="https",
    ),
    "jobs": CurrentJobSitemap,
    "podcast": GenericSitemap(
        {"queryset": Episode.objects.all(), "date_field": "updated_datetime"}, priority=0.8, protocol="https"
    ),
    "makers": GenericSitemap(
        {
            "queryset": Maker.objects.filter(
                projects__published=True,
                projects__active=True,
                projects__might_be_spam=False,
            )
            .order_by("pk")
            .distinct(),
            "date_field": "updated_date",
        },
        priority=0.7,
        protocol="https",
    ),
    "developers": GenericSitemap(
        {
            "queryset": Developer.objects.listed().order_by("pk"),
            "date_field": "modified",
        },
        priority=0.7,
        protocol="https",
    ),
}
