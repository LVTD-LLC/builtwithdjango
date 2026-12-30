---
id: 164
created: '2026-12-19T09:00:00+00:00'
modified: '2026-12-30T09:30:00+00:00'
title: 'Django SaaS Boilerplates Compared: Pegasus, Cookiecutter and More'
slug: django-saas-boilerplates
status: PB
description: "SaaS Pegasus, Cookiecutter Django, Djass and Django-SAAS-Boilerplate checked from their source: Django pins, billing, teams, price and install results."
level: INTERMEDIATE
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
A Django SaaS boilerplate saves you the first two weeks: sign-up, email, settings, a front-end build, background jobs and, sometimes, Stripe billing. The four you are most likely to find in December 2026 are very different products. One is a free project generator with no billing at all. One is a paid kit with teams built in. One is a paid generator. And one is a free repository whose last commit was in October 2024.

**[SaaS Pegasus](https://builtwithdjango.com/projects/saas-pegasus)** is the one to pick if you need Stripe subscriptions *and* teams on day one. **[Cookiecutter Django](https://github.com/cookiecutter/cookiecutter-django)** is the free choice when you want a well-maintained production layout and will write billing yourself. **[Djass](https://builtwithdjango.com/projects/djass)** generates a starter with optional Stripe, analytics, AI and MCP integrations, but no teams. **[Django-SAAS-Boilerplate](https://builtwithdjango.com/projects/django-saas-boilerplate-opensource)** still pins Django 4.2, which stopped receiving security fixes in April 2026.

We checked all four on **December 19, 2026**. We read each project's dependency files and public feature and pricing pages, ran the script at the end of this article, and installed the two free repositories in fresh virtual environments.

**Disclosure:** Djass and Built with Django are both made by LVTD, LLC. We have written its section from the same kind of evidence as the others, and listed where the alternatives beat it.

## At a glance

| | SaaS Pegasus | Cookiecutter Django | Djass | Django-SAAS-Boilerplate |
|---|---|---|---|---|
| Price | Free open-source edition; Pro $449 on sale (list $649), one-time | Free | $999, one-time | Free |
| License | MIT (open-source edition) | BSD-3-Clause | Paid product | MIT |
| How you start | Fork the repo, or the online codebase creator / CLI | `cookiecutter` prompts | Web form, CLI, API or MCP | Clone the repo |
| Django | `Django>=6.0` (lock file: 6.0.9) | `django==6.0.11` | `django>=6.0.5` | `django==4.2.11` |
| Python | 3.14+ | 3.14 only (`==3.14.*`) | 3.14.5+ | `.python-version` says 3.10 |
| Stripe subscriptions | Pro only | No | Optional (`use_stripe`) | Yes, via django-payments |
| Teams / multi-tenancy | Pro only | No | No | No |
| Background jobs | Celery + Redis | Celery (optional) | Django-Q2 | None |
| API | Django REST Framework | DRF or Django Ninja (optional) | Django Ninja | DRF Simple JWT |
| Latest activity | Version 2026.11.1, Nov 26, 2026 | Release 2026.12.14 | Updated December 2026 | Last commit Oct 26, 2024 |

Prices are as listed on each project's site on December 19, 2026. If background jobs decide it for you, see [which task queues 24 open-source Django projects use](https://builtwithdjango.com/blog/django-task-queues).

## SaaS Pegasus: billing and teams already built

SaaS Pegasus has been sold since 2019 and is the oldest of the four. Its creator, Cory Zue, talked about building it on the [Built with Django podcast](https://builtwithdjango.com/podcast/from-cto-to-indiehacker-with-cory-zue).

It comes in two editions, and the difference matters more than anything else in this article.

The **open-source edition** ([saaspegasus/django-boilerplate](https://github.com/saaspegasus/django-boilerplate), MIT) gives you Django 6 on Python 3.14, django-allauth sign-up and email verification, HTMX with Alpine.js, Tailwind 4 with DaisyUI through django-vite, a Django REST Framework API, Celery with Redis, Docker Compose for Postgres and Redis, and GitHub Actions CI. It does **not** include Stripe, teams, social login, two-factor authentication, API keys or production deployment. Its README lists all of those as Pro features.

**Pegasus Pro** is a one-time purchase that adds those features plus a built-in AI chat app, an MCP server, Wagtail, internationalization, websockets and deployment support for Render, Fly and Kamal, among others. The current Unlimited plan is $449 on sale (list price $649). It covers unlimited projects and one year of updates. You configure a project in the online codebase creator or with the `pegasus` CLI, then clone the generated code.

**What we ran:** we cloned the open-source edition at commit `e9eded2` (November 26, 2026), ran `uv sync` and `python manage.py check` with the repository's `.env.example`. It installed on Python 3.14.7 and the check reported no issues. The lock file resolves Django 6.0.9; the current 6.0 patch release is 6.0.11, so run `uv lock --upgrade-package django` before you start. On Python 3.13 or older, `uv sync` refuses to install, because the project requires Python 3.14 or newer.

Choose Pegasus if your first customers are companies with several users, so you need **teams, invitations and per-seat billing** from the start. Those are the parts of a SaaS app that take longest to get right, and Pegasus is the only option here that ships them.

## Cookiecutter Django: free, current, no billing

[Cookiecutter Django](https://github.com/cookiecutter/cookiecutter-django) (BSD-3-Clause, about 13,600 GitHub stars) is a project generator rather than a SaaS kit. Its December 14, 2026 release pins `django==6.0.11` and django-allauth with multi-factor authentication, and generated projects require Python 3.14 (`requires-python = "==3.14.*"`). The prompts let you choose Docker, Celery, async with Uvicorn, DRF or Django Ninja, Sentry, Whitenoise, a mail service, a cloud storage provider and a CI system.

There is no billing, team, pricing-page or subscription code. If you only need a solid starting layout and you are happy to write the Stripe integration yourself, it is the best-maintained free option of the four. Our [Cookiecutter Django guide](https://builtwithdjango.com/blog/creating-django-cookiecutter) walks through a generated project and the `psycopg-c` build error you may hit on the way.

## Djass: a paid generator without teams

[Djass](https://djass.dev/) generates a new Django repository from a web form, a CLI, an API or an MCP server, so a coding agent can request the project for you. It costs **$999 once**, with unlimited generations. Unlike Pegasus, there is no free edition to try. The generator options are public, but you need to pay before you can download a project.

The current starter template requires `django>=6.0.5` and Python 3.14.5 or newer. Authentication uses Django's built-in `User`, a related `Profile`, and django-allauth set up for email-only login. Background jobs run on Django-Q2 rather than Celery, and the API uses Django Ninja. Stripe, S3 storage, PostHog, Sentry, Healthchecks, AI calls, an in-app MCP server, a blog, product docs and CI are build-time options you switch on or off. Several of them are on by default, so set each one explicitly.

Djass's documentation states that **there is no teams option**: you build workspaces, membership and roles yourself. It also says that generating a project neither deploys it nor checks that it works.

Where Pegasus wins over Djass:

- **Teams and multi-tenancy** are built into Pegasus Pro. In Djass, you write them yourself.
- **Price:** Pegasus Unlimited costs less ($449 on sale, $649 list, against $999), although it includes one year of updates rather than lifetime access.
- **Try before you buy:** Pegasus has a free MIT edition you can fork today. Djass has no free tier.

Choose Djass if you want an agent to generate the repository, and if you need integrations such as PostHog, Healthchecks or an MCP endpoint more than you need teams. If MCP is the only one you need, you can [add an MCP server to a Django project you already have](https://builtwithdjango.com/blog/build-a-hosted-mcp-server-in-django-with-fastmcp).

## Django-SAAS-Boilerplate: free, but pinned to an unsupported Django

[Django-SAAS-Boilerplate](https://github.com/PaulleDemon/Django-SAAS-Boilerplate) (MIT, about 290 stars) is the most complete of the free options on paper. It includes a landing page, a pricing page, Stripe recurring payments via django-payments, a custom user model with email verification, a blog with a Trix editor, a contact form, a sitemap and robots.txt, the Unfold admin and Tailwind through django-tailwind.

Its `requirements.txt` pins **`django==4.2.11`**. Django 4.2 LTS reached the end of extended support on **April 7, 2026**, and the last 4.2 release was 4.2.30, so this pin is 19 patch releases behind and no longer receives security fixes. The most recent commit to the repository is from October 26, 2024.

**What we ran:**

- On **Python 3.13**, installing `requirements.txt` fails: the pinned `pillow==10.3.0` has no wheels for Python 3.13 and would have to be built from source. The repository's `.python-version` says 3.10.
- On **Python 3.12**, everything installs. But `manage.py check` stops with `ImproperlyConfigured: Set the STRIPE_TEST_API_KEY environment variable`, because `.env.local.example` doesn't include the Stripe variables. They are listed in the README's payment section. Once we added them, together with `BREVO_API_KEY`, `MAIL_ENABLED` and `SMTP_LOGIN`, the check passed and the migrations ran on the default SQLite database.

It's useful for reading how a small Django SaaS fits together. If you build on it, upgrade Django to a supported release, and update the dependencies that come with it, such as `django-unfold==0.34.0`, before you write any product code. That upgrade is your first project, not a detail.

## Which one to choose

- **You need teams and per-seat Stripe billing on day one:** SaaS Pegasus Pro.
- **You want a free, maintained production layout and will add billing yourself:** Cookiecutter Django.
- **You want to see how Pegasus is organised before paying:** the Pegasus open-source edition.
- **You want an agent to generate the repository, with optional analytics, monitoring and MCP integrations, and you'll build teams yourself:** Djass.
- **You want to study a complete small SaaS codebase:** Django-SAAS-Boilerplate, as reading material. Upgrade Django before you ship anything built on it.

Whichever you choose, the starter gives you code, not a working business. Two things are still your job: checking that your first test-mode Stripe subscription grants the right access, and checking that one customer cannot read another customer's records. Our [object-level permissions guide](https://builtwithdjango.com/blog/django-object-level-permissions) covers the second.

To see what people have built with Django, including with some of these starters, browse the [Built with Django projects directory](https://builtwithdjango.com/projects/).

## Check the pins yourself

Versions change faster than articles. This standard-library script prints the current Django pin of the three public repositories:

```python
"""Print the Django pin and Python requirement of public Django SaaS starters."""
import re
import urllib.request

FILES = {
    "SaaS Pegasus (open source)": "https://raw.githubusercontent.com/saaspegasus/django-boilerplate/main/pyproject.toml",
    "Cookiecutter Django": "https://raw.githubusercontent.com/cookiecutter/cookiecutter-django/master/%7B%7Bcookiecutter.project_slug%7D%7D/requirements/base.txt",
    "Django-SAAS-Boilerplate": "https://raw.githubusercontent.com/PaulleDemon/Django-SAAS-Boilerplate/main/requirements.txt",
}

for name, url in FILES.items():
    text = urllib.request.urlopen(url, timeout=20).read().decode()
    pins = re.findall(r'^\s*"?(django[=<>~!][^",#\s]*)', text, re.I | re.M)
    python = re.findall(r'^requires-python\s*=\s*"([^"]+)"', text, re.M)
    print(f"{name}: {', '.join(pins) or 'no Django pin'}"
          + (f" (Python {python[0]})" if python else ""))
```

On December 19, 2026 it printed:

```
SaaS Pegasus (open source): Django>=6.0 (Python >=3.14)
Cookiecutter Django: django==6.0.11
Django-SAAS-Boilerplate: django==4.2.11
```

Djass isn't included because its starter template is not public.

If you'd rather pay someone to build on top of one of these, compare [12 Django development companies](https://builtwithdjango.com/blog/django-development-companies) first.
