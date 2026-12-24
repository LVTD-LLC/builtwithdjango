"""/llms.txt: a plain-text map of the site for AI assistants (llmstxt.org layout).

Guides and the project count come from the same sources as the sitemap, so a new
guide appears here without an edit. Projects, makers, developers and jobs stay in
the sitemap: there are hundreds of them.
"""

from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_safe

from blog.content import published_posts
from projects.models import Project

SOURCE_URL = "https://github.com/LVTD-LLC/builtwithdjango"


def sentence(text):
    text = " ".join(text.split())
    return text if text.endswith((".", "?", "!")) else f"{text}."


def render_llms_txt(base):
    def link(title, name, description="", **kwargs):
        suffix = f": {description}" if description else ""
        return f"- [{title}]({base}{reverse(name, kwargs=kwargs or None)}){suffix}"

    total = Project.objects.filter(published=True, active=True, might_be_spam=False).count()
    noun = "project" if total == 1 else "projects"
    lines = [
        "# Built with Django",
        "",
        "> A directory of websites and apps built with Django, with practical Django guides, "
        "current Django jobs and a list of Django developers open to work. Each project page "
        "says what the product does and who made it.",
        "",
        f"The directory lists {total} {noun}. "
        "This is an independent community resource, not affiliated with the Django Software Foundation.",
        "",
        "## Directory",
        "",
        link(
            "Projects",
            "projects",
            "SaaS products, tools, side projects and open-source codebases, with search, "
            "an open-source filter and guided code-reading paths",
        ),
        f"- [Project pages]({base}/sitemap.xml): one page per project at `/projects/{{slug}}`, "
        "listed in the sitemap",
        link("Makers", "makers", "the people behind the listed projects"),
        link(
            "Developers",
            "developers",
            "Django developers open to freelance, contract and full-time work, with availability, "
            "role, location and a contact email",
        ),
    ]
    posts = published_posts()
    if posts:
        lines += [
            "",
            "## Guides",
            "",
            link("Blog", "blog", "every Django tutorial, article and update, newest first"),
        ]
        for post in posts:
            updated = f"Updated {post.modified:%Y-%m-%d}."
            description = f"{sentence(post.description)} {updated}" if post.description.strip() else updated
            lines.append(link(post.title, "post", description, slug=post.slug))
    lines += [
        "",
        "## Jobs",
        "",
        link("Django jobs", "jobs", "current Django job postings"),
        "",
        "## Tools",
        "",
        link(
            "Django secret key generator",
            "generate_django_secret_page",
            "generates a random 50-character Django secret key",
        ),
        link("Django template formatter", "format_html_view", "formats Django HTML templates"),
        "",
        "## Feeds",
        "",
        link("Blog RSS", "blog_feed", "new guides"),
        link("Jobs RSS", "jobs_feed", "new job postings"),
        f"- [Sitemap]({base}/sitemap.xml): every public page",
        "",
        "## Optional",
        "",
        link("Submit a project", "submit_project", "a form for signed-in users"),
        link("Post a job", "post_job", "a form for signed-in users"),
        link("Newsletter", "newsletter_home", "new projects, guides, jobs and podcast episodes by email"),
        link("Podcast archive", "podcast_episodes", "past episodes; the podcast is no longer in production"),
        link("Advertise", "advertize", "paid sponsorship; ads on the site are labelled"),
        link("Support", "support", "tools and services used to run the site"),
        link("Terms", "terms-of-service"),
        f"- [Source code]({SOURCE_URL}): the code that runs this site",
    ]
    return "\n".join(lines) + "\n"


@require_safe
@cache_control(public=True, max_age=3600)
def llms_txt(request):
    base = getattr(settings, "SITE_URL", "").rstrip("/") or request.build_absolute_uri("/").rstrip("/")
    return HttpResponse(render_llms_txt(base), content_type="text/plain; charset=utf-8")
