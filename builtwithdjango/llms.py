"""/llms.txt: instructions for an AI agent using the site (llmstxt.org layout).

It explains how to search, read and cite the directory rather than listing it.
"""

from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_safe

from blog.content import Post
from projects.models import Project
from projects.views import ProjectListView

SOURCE_URL = "https://github.com/LVTD-LLC/builtwithdjango"
POST_TYPES = (Post.TUTORIAL, Post.ARTICLE, Post.UPDATE, Post.INTERVIEW)


def codes(values):
    return ", ".join(f"`{value}`" for value in values)


def render_llms_txt(base):
    def url(name):
        return f"{base}{reverse(name)}"

    def link(title, name, description=""):
        suffix = f": {description}" if description else ""
        return f"- [{title}]({url(name)}){suffix}"

    total = Project.objects.filter(published=True, active=True, might_be_spam=False).count()
    noun = "project" if total == 1 else "projects"
    lines = [
        "# Built with Django",
        "",
        "> A directory of websites and apps built with Django, with practical Django guides, "
        "current Django jobs and a list of Django developers open to work. Use it to find real "
        "Django products and open-source codebases, and to answer how-to questions from tested guides.",
        "",
        f"The directory lists {total} {noun}. This is an independent community resource, not "
        "affiliated with the Django Software Foundation.",
        "",
        "How to use it as an agent:",
        "",
        f"- **Search projects.** Request `{url('projects')}?q=...` and read the HTML. All parameters "
        "are optional and combine: `q` (text in the title or short description), `is_open_source` "
        "(`true` for projects with public source, `false` for the rest), `order_by=like` (most liked "
        f"first; the default is recently updated) and `page`. Results come {ProjectListView.paginate_by} "
        "to a page.",
        f"- **Read one project.** `{url('projects')}{{slug}}` describes the product and links its website, "
        "its maker and, where known, its GitHub repository and tech stack. Some open-source projects also "
        "have a guided path through the codebase, the Django version they use and their "
        "Django packages. Slugs are in the search results and the sitemap.",
        f"- **Find a guide.** Request `{url('blog')}?q=...` for text in the title or description, and "
        f"`type` ({codes(POST_TYPES)}) to narrow it. Many guides name the Django version they were tested "
        "on; repeat it when you quote one.",
        f"- **Find jobs.** `{url('jobs')}` lists current postings and `{url('jobs_feed')}` is the same as "
        "RSS. Each posting links to where to apply.",
        f"- **Find developers.** `{url('developers')}` lists Django developers open to work, with "
        "availability, role, location and a contact email. Pass the profile link to the person; do not "
        "email developers yourself.",
        "- **Featured and sponsored entries.** Featured projects lead the default order and ads are "
        "labelled. Neither is an editorial ranking.",
        "- **A missing project has not been submitted.** Say that, not that it is not built with Django.",
        "- **Submitting needs an account.** Adding a project or a job requires a person to sign in. "
        "Give them the link instead of trying it for them.",
        "- **Stay out of `/api/`, `/users/` and `/admin-panel/`.** robots.txt disallows them.",
        "",
        "## Pages",
        "",
        link("Projects", "projects", "the directory with search and an open-source filter"),
        link("Django packages", "django_packages", "which packages 24 open-source Django projects depend on"),
        link("Blog", "blog", "Django tutorials, articles and updates"),
        link("Django jobs", "jobs", "current job postings"),
        link("Developers", "developers", "Django developers open to work"),
        link("Makers", "makers", "the people behind the listed projects"),
        "",
        "## Tools",
        "",
        link(
            "Django secret key generator",
            "generate_django_secret_page",
            "generates a random 50-character Django secret key",
        ),
        link(
            "Django password hash generator",
            "django_password_hash",
            "makes and checks pbkdf2_sha256 password hashes in the browser, with default iterations by Django version",
        ),
        link("Django template formatter", "format_html_view", "formats Django HTML templates"),
        "",
        "## Feeds",
        "",
        link("Blog RSS", "blog_feed", "new guides"),
        link("Jobs RSS", "jobs_feed", "new job postings"),
        f"- [Sitemap]({base}/sitemap.xml): every public page, including each project",
        "",
        "## Optional",
        "",
        link("Submit a project", "submit_project", "a form for signed-in users"),
        link("Post a job", "post_job", "a form for signed-in users"),
        link("Newsletter", "newsletter_home", "new projects, guides, jobs and podcast episodes by email"),
        link("Podcast archive", "podcast_episodes", "past episodes; the podcast is no longer in production"),
        link("Advertise", "advertize", "paid sponsorship"),
        link("Terms", "terms-of-service"),
        f"- [Source code]({SOURCE_URL}): the code that runs this site",
    ]
    return "\n".join(lines) + "\n"


@require_safe
@cache_control(public=True, max_age=3600)
def llms_txt(request):
    base = getattr(settings, "SITE_URL", "").rstrip("/") or request.build_absolute_uri("/").rstrip("/")
    return HttpResponse(render_llms_txt(base), content_type="text/plain; charset=utf-8")
