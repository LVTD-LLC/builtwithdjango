"""Well-known Django sites and apps in the catalog, with the Django version their source requires.

Each version is the release series named in the project's own dependency file on its default branch at
``commit``. It describes the source code on ``CHECKED_ON``, not necessarily the version a hosted site runs.
"""

from dataclasses import dataclass
from datetime import date

CHECKED_ON = date(2026, 12, 22)


@dataclass(frozen=True)
class DjangoExample:
    slug: str
    name: str
    summary: str
    django: str
    repository: str
    commit: str
    path: str

    @property
    def source_url(self):
        return f"https://github.com/{self.repository}/blob/{self.commit}/{self.path}"


EXAMPLE_GROUPS = [
    (
        "Team chat, documents and project management",
        [
            DjangoExample(
                "zulip",
                "Zulip",
                "Team chat that sorts every conversation into topics.",
                "5.2",
                "zulip/zulip",
                "fb820785a965b67c4ba0fcc6a4632253eb3af7b3",
                "pyproject.toml",
            ),
            DjangoExample(
                "plane",
                "Plane",
                "Project management with tasks, sprints and docs.",
                "5.2",
                "makeplane/plane",
                "995d3e6ff89cfe9cf32e186e315a72d81544f040",
                "apps/api/pyproject.toml",
            ),
            DjangoExample(
                "docs",
                "Docs",
                "A collaborative text editor built with Django and React.",
                "5.2",
                "suitenumerique/docs",
                "2f11e887679c330d09a327f9655ec64197459b01",
                "src/backend/uv.lock",
            ),
        ],
    ),
    (
        "Online shops, tickets and events",
        [
            DjangoExample(
                "saleor",
                "Saleor",
                "A headless, GraphQL-first commerce platform.",
                "5.2",
                "saleor/saleor",
                "30e96205b5ec2045a8f298aea62f831a296eecfe",
                "pyproject.toml",
            ),
            DjangoExample(
                "pretix",
                "pretix",
                "A ticket shop for conferences, festivals, concerts and exhibitions.",
                "5.2",
                "pretix/pretix",
                "b73cea601ad6fdefaea0c42937e35ca5ba82f7f7",
                "pyproject.toml",
            ),
            DjangoExample(
                "pretalx",
                "pretalx",
                "Conference planning: talk proposals, reviews and schedules.",
                "6.1",
                "pretalx/pretalx",
                "4df507af0960c244b99fcb388c20e799cf01e7bb",
                "pyproject.toml",
            ),
        ],
    ),
    (
        "Publishing and documentation",
        [
            DjangoExample(
                "pythonorg",
                "Python.org",
                "The official website of the Python language.",
                "5.2",
                "python/pythondotorg",
                "0348f6b3a05cf5ebc7df7a71e6b2697696c22358",
                "pyproject.toml",
            ),
            DjangoExample(
                "read-the-docs",
                "Read the Docs",
                "Documentation hosting that builds sites from Git repositories.",
                "5.2",
                "readthedocs/readthedocs.org",
                "6c6cf410a1f87794bf95b59609057a065cb6a323",
                "requirements/pip.txt",
            ),
            DjangoExample(
                "openstax",
                "OpenStax",
                "Free textbooks. Its content management system uses Wagtail on top of Django.",
                "6.0",
                "openstax/openstax-cms",
                "75c4d926ebf91eac16ebcab84524dfa1515d31cb",
                "requirements/base.txt",
            ),
        ],
    ),
    (
        "Infrastructure and monitoring",
        [
            DjangoExample(
                "sentry",
                "Sentry",
                "Error tracking and performance monitoring for developers.",
                "5.2",
                "getsentry/sentry",
                "1b18a43e6faad41ab2225c2570d27cf46e082fc4",
                "uv.lock",
            ),
            DjangoExample(
                "netbox",
                "NetBox",
                "A source of truth for networks: IP addresses, racks, cables and circuits.",
                "6.1",
                "netbox-community/netbox",
                "22c4bfbcf52827489013e459f7df6b494b00fef1",
                "requirements.txt",
            ),
            DjangoExample(
                "awx",
                "AWX",
                "A web interface and API for running Ansible.",
                "5.2",
                "ansible/awx",
                "007e21f7c044206716b88dc561dda0871a604a71",
                "requirements/requirements.txt",
            ),
            DjangoExample(
                "healthchecks",
                "Healthchecks",
                "Cron job and scheduled task monitoring.",
                "6.1",
                "healthchecks/healthchecks",
                "54c16e9243a4e43a695ca24b1d547f266aa7fe17",
                "requirements.txt",
            ),
        ],
    ),
    (
        "Data collection, maps and machine learning",
        [
            DjangoExample(
                "kobotoolbox",
                "KoboToolbox",
                "Survey forms and data collection, including offline responses.",
                "5.2",
                "kobotoolbox/kpi",
                "329ae4540e4bfb14980a36b2dc3326f4e64f4788",
                "dependencies/pip/requirements.txt",
            ),
            DjangoExample(
                "geonode",
                "GeoNode",
                "Geographic datasets and interactive maps.",
                "5.2",
                "GeoNode/geonode",
                "34460a35b654e0c369e9e76cfe6ebf1fc66b9bcc",
                "pyproject.toml",
            ),
            DjangoExample(
                "cvat",
                "CVAT",
                "Image and video labeling for computer vision.",
                "5.2",
                "cvat-ai/cvat",
                "598eb424c4638e27df158ab4099b51449865c169",
                "cvat/requirements/base.txt",
            ),
        ],
    ),
    (
        "Translation",
        [
            DjangoExample(
                "weblate",
                "Weblate",
                "Collaborative translation connected to a code repository.",
                "6.0",
                "WeblateOrg/weblate",
                "4459e2cc1f324106cd25074b36414eba9f7a6383",
                "pyproject.toml",
            ),
            DjangoExample(
                "pontoon",
                "Pontoon",
                "Mozilla's translation platform.",
                "5.2",
                "mozilla/pontoon",
                "d328b1235e904143f49bf670428c1bfa4c48232f",
                "requirements/1-prod.txt",
            ),
        ],
    ),
    (
        "Files, media and bookmarks",
        [
            DjangoExample(
                "paperless-ngx",
                "Paperless-ngx",
                "A searchable archive for scanned documents and PDFs.",
                "5.2",
                "paperless-ngx/paperless-ngx",
                "37537671a24f47a4aba01801cea4b786d9a6337d",
                "pyproject.toml",
            ),
            DjangoExample(
                "mediacms",
                "MediaCMS",
                "A video and media content management system.",
                "5.2",
                "mediacms-io/mediacms",
                "bc09f24a3bd327d0750ee31f7ca8f061a1298669",
                "requirements.txt",
            ),
            DjangoExample(
                "linkding",
                "linkding",
                "A self-hosted bookmark manager.",
                "6.1",
                "sissbruecker/linkding",
                "33a9c58f57225a81d820ebd47bae653264fcbc59",
                "uv.lock",
            ),
        ],
    ),
    (
        "Food, fitness and inventory",
        [
            DjangoExample(
                "tandoor-dev",
                "Tandoor",
                "A recipe manager and meal planner.",
                "5.2",
                "TandoorRecipes/recipes",
                "ba2e2fa9c27687bbc3b56ce98c840a66458d64a5",
                "requirements.txt",
            ),
            DjangoExample(
                "wger",
                "wger",
                "Workout, nutrition and weight tracking.",
                "6.0",
                "wger-project/wger",
                "0e1df97834d1cd933d7aeaf7bbd75b63780c233d",
                "pyproject.toml",
            ),
            DjangoExample(
                "inventree",
                "InvenTree",
                "Parts and stock management.",
                "5.2",
                "inventree/InvenTree",
                "ea8b54d468c98e6a775d5612c10ce648a20ec96c",
                "src/backend/requirements.txt",
            ),
        ],
    ),
]

EXAMPLES = {example.slug: example for _, examples in EXAMPLE_GROUPS for example in examples}


def listed_example_groups(listed_slugs):
    """Return the groups that still have a public listing, without the projects that lost theirs."""
    groups = []
    for name, examples in EXAMPLE_GROUPS:
        if listed := [example for example in examples if example.slug in listed_slugs]:
            groups.append((name, listed))
    return groups


def example_for(project):
    if project.published and project.active and not project.might_be_spam:
        return EXAMPLES.get(project.slug)
    return None
