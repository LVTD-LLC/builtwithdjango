---
id: 4
created: '2022-05-04 21:41:18.280000+00:00'
modified: '2026-12-19 09:00:00+00:00'
title: 'Django Cookiecutter: Cookiecutter Django or Your Own Template'
slug: creating-django-cookiecutter
status: PB
description: Generate a project with Cookiecutter Django (tested on Django 6.0 and Python 3.14, including the
  psycopg build error), or build and test your own minimal Django Cookiecutter template.
unsplashID: z8kriatLFdA
icon: image/upload/v1659728611/blog-post-icon-prod/jxauo4p1y1xdtr3pt5uz.png
level: BEGINNER
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 8
  name: Python
  slug: python
- id: 9
  name: Cookiecutter
  slug: cookiecutter
author: 1
---
A Django Cookiecutter is a project template: `cookiecutter.json` defines the questions, and a directory named `{{ cookiecutter.project_slug }}` holds the files to generate. Start with a small working Django project, replace its package name with that variable, then generate a separate project and run Django's checks inside it.

Many people searching for "cookiecutter django" want [Cookiecutter Django](https://github.com/cookiecutter/cookiecutter-django), the maintained community template, rather than a guide to writing one. The first section below shows what generating a project with it involves today. The rest of the guide builds your own minimal template. If you only need a normal Django project, follow the [basic Django setup](/blog/basic-django-setup) instead.

## Cookiecutter Django or your own template?

- **Use Cookiecutter Django** when you want a large, opinionated starting point that you will not design yourself: split settings, django-allauth signup with a custom user model, PostgreSQL, and optional Docker, Celery, Sentry, DRF or Django Ninja. You choose those through its [project generation options](https://cookiecutter-django.readthedocs.io/en/latest/1-getting-started/project-generation-options.html) when the project is created. It has no Stripe billing or teams; if you need those, see our [Django SaaS boilerplate comparison](https://builtwithdjango.com/blog/django-saas-boilerplates).
- **Build your own template** when your team keeps recreating the same small layout, you do not want PostgreSQL or a signup system by default, or you want to publish your own conventions. That is what the rest of this guide does.

### Generate a Cookiecutter Django project

This was checked on 8 December 2026 against Cookiecutter Django's `main` branch at commit `c984cc0` (3 December 2026), using Cookiecutter 2.7.1 and uv 0.13.9 on Linux. Every default was accepted except the project name:

```bash
uvx --from "cookiecutter==2.7.1" cookiecutter https://github.com/cookiecutter/cookiecutter-django --no-input project_name="Ticket Desk"
```

Leave out `--no-input` and the name to answer each prompt yourself, as the project's README shows. The generated `ticket_desk` project pinned Django 6.0.11, required Python 3.14 (`requires-python = "==3.14.*"`) and was configured for PostgreSQL only. The template changes often, so check its README before relying on these versions.

Without Docker, the first `uv sync` failed while building `psycopg-c`, with `fatal error: pg_config.h: No such file or directory`. The generated project's main dependencies request `psycopg[c]`, a C extension that compiles against the PostgreSQL client headers. Psycopg's [installation guide](https://www.psycopg.org/psycopg3/docs/basic/install.html) lists `libpq-dev` (on Debian and Ubuntu) and `pg_config` among the prerequisites, so install those and run `uv sync` again.

On a machine where you cannot install system packages, this local-only workaround skips the C build and relies on the `psycopg[binary]` package in the generated development dependencies:

```bash
uv sync --no-install-package psycopg-c
```

uv's [command reference](https://docs.astral.sh/uv/reference/cli/) warns that excluding packages can leave an environment broken; use this only to run the project locally, not as a production setting.

With a local PostgreSQL 15 database and `DATABASE_URL` pointing at it, `manage.py check` reported no issues, `migrate` completed, the 22 generated tests passed, and the development server returned HTTP 200 for the home and signup pages. For the full sequence, including database creation and Redis when Celery is enabled, follow Cookiecutter Django's [local development guide](https://cookiecutter-django.readthedocs.io/en/latest/2-local-development/developing-locally.html). These are local development checks, not a production deployment test.

## Build your own minimal template

The rest of this walkthrough creates a small template from a fresh `startproject`, generates a separate project from it, and runs Django's checks inside the output.

### Set up a disposable workspace

The commands below were checked with Python 3.11, Django 5.2.18 and Cookiecutter 2.6.0. These are a reproducible baseline, not a claim that they are the newest releases. The shell examples use macOS/Linux syntax; Windows virtual-environment activation differs.

Use a fresh directory outside any existing application. Create and activate a virtual environment, then install the two packages:

```bash
mkdir django-template-workspace
cd django-template-workspace
python -m venv .venv
source .venv/bin/activate
python -m pip install "Django==5.2.18" "cookiecutter==2.6.0"
mkdir bwd-django-cookiecutter
cd bwd-django-cookiecutter
django-admin startproject use_weird_name
```

These use Django's [startproject command](https://docs.djangoproject.com/en/5.2/ref/django-admin/#startproject) and Cookiecutter's [template creation layout](https://cookiecutter.readthedocs.io/en/2.6.0/tutorials/tutorial2.html). The virtual environment stays **outside** the template, so it is not copied into generated projects.

### Turn the project into a template

Open `bwd-django-cookiecutter` in your editor. Search the generated Python files for `use_weird_name` and replace that text with `{{ cookiecutter.project_slug }}`. This includes the settings-module references in `manage.py`, `asgi.py` and `wsgi.py`, plus the URL and WSGI settings in `settings.py`.

Rename both directories called `use_weird_name` to the literal name `{{ cookiecutter.project_slug }}`. Editor text replacement does not rename directories. The outer one contains `manage.py`; the inner one is the Python package.

Do not distribute the secret key generated by `startproject`. In the inner `settings.py`, add `import os` and replace the complete `SECRET_KEY = ...` line with:

```python
import os

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
```

Keep only one `import os` if your file already has it. This follows Django's [environment-based secret-key guidance](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/#secret-key), using an application-specific environment-variable name. Each generated application must receive its own secret; this template intentionally has no fallback key. Do not commit real secrets to your template or generated repository.

At the template root, alongside the outer directory, create `cookiecutter.json` with exactly this content:

```json
{
  "project_name": "My Awesome Project",
  "project_slug": "{{ cookiecutter.project_name.lower()|replace(' ', '_')|replace('-', '_')|replace('.', '_')|trim() }}"
}
```

`cookiecutter.json` is **strict JSON**: no `/* comments */`, `// comments` or trailing commas. Put explanations outside the file. The earlier version of this tutorial included comments in its JSON examples; those fail before Cookiecutter can generate a project.

The slug expression supplies a default, not a validator. Choose a Python package name such as `my_awesome_project`: no spaces, hyphens, leading digit or Python keyword such as `class`. You can override it when prompted. See Cookiecutter's [input-variable documentation](https://cookiecutter.readthedocs.io/en/2.6.0/advanced/templates_in_context.html).

Your template now looks like this; the braces in the directory names are literal:

```text
bwd-django-cookiecutter/
├── cookiecutter.json
└── {{ cookiecutter.project_slug }}/
    ├── manage.py
    └── {{ cookiecutter.project_slug }}/
        ├── __init__.py
        ├── asgi.py
        ├── settings.py
        ├── urls.py
        └── wsgi.py
```

### Validate, generate, then enter the output

From `bwd-django-cookiecutter`, first check the JSON, then return to the workspace directory and generate a project:

```bash
python -m json.tool cookiecutter.json
cd ..
cookiecutter ./bwd-django-cookiecutter
```

This follows Cookiecutter's [local-template usage](https://cookiecutter.readthedocs.io/en/2.6.0/usage.html). Accept the defaults for the first run. The new `my_awesome_project` directory appears beside `bwd-django-cookiecutter`, not inside the template's Python package. Never run `manage.py` inside a directory whose name still contains `{{ ... }}`.

Enter the generated project and provide a development key. In the same activated shell:

```bash
cd my_awesome_project
export DJANGO_SECRET_KEY="$(python -c 'from secrets import token_urlsafe; print(token_urlsafe(50))')"
python manage.py check
python manage.py migrate
python manage.py runserver
```

The key command uses Python's [secrets module](https://docs.python.org/3.11/library/secrets.html#secrets.token_urlsafe) and keeps the generated value out of terminal output. Do not print or paste it into a commit. A new terminal needs the variable set again. For deployment, configure a persistent, unique secret through your hosting environment or secret manager; do not generate a different key on each server restart.

Check that port 8000 is available before starting the server. If another project uses it, leave that service alone and use a free port, for example `python manage.py runserver 8001`. Open the matching local URL. Django's development welcome page confirms that the generated settings and URL configuration load; it does not certify production readiness. Stop your server with Ctrl+C.

The migration and server commands are documented in Django's [management-command reference](https://docs.djangoproject.com/en/5.2/ref/django-admin/). `runserver` is for development, not production. Before sharing the generated project, use the [version-control guide](/blog/django-version-control) to keep local databases, virtual environments and secret files out of Git.

### Optionally add Poetry metadata

Get the minimal template working before adding more choices. For a Poetry 2 dependency-only project, add `project_description` to the context file:

```json
{
  "project_name": "My Awesome Project",
  "project_slug": "{{ cookiecutter.project_name.lower()|replace(' ', '_')|replace('-', '_')|replace('.', '_')|trim() }}",
  "project_description": "A small Django project"
}
```

Then create this `pyproject.toml` inside the **outer** `{{ cookiecutter.project_slug }}` directory, beside `manage.py`:

```toml
[project]
name = "{{ cookiecutter.project_slug }}"
description = {{ cookiecutter.project_description | tojson }}
requires-python = ">=3.11,<4.0"
dependencies = ["Django==5.2.18"]

[tool.poetry]
package-mode = false
```

Jinja’s [`tojson` filter](https://jinja.palletsprojects.com/en/stable/templates/#jinja-filters.tojson) quotes and escapes the description instead of inserting it into an already quoted string. This block was checked with Poetry 2.2.1 and ordinary descriptions containing quotes and backslashes. It uses Poetry's [non-package mode](https://python-poetry.org/docs/basic-usage/#operating-modes); it does not build or publish a Python package.

Generate into a different output directory so you do not overwrite your first project. From the workspace directory, with the same virtual environment still active and Poetry 2 installed:

```bash
cookiecutter ./bwd-django-cookiecutter --output-dir generated-with-poetry
cd generated-with-poetry/my_awesome_project
poetry check
poetry install
poetry run python manage.py check
```

Keep `DJANGO_SECRET_KEY` set for the last command. Poetry resolves a separate environment when needed; the generated dependency declaration, not the template author's globally installed Django, controls that environment. Keep the generated `poetry.lock` with that project. For Poetry installation and environment setup, use the [tested setup guide](/blog/basic-django-setup).

## Troubleshooting and next steps

- **JSON decoding error:** run `python -m json.tool cookiecutter.json`. Remove comments and trailing commas; renaming the file does not fix its syntax.
- **No `manage.py` in the current directory:** enter the generated output, not the template root or inner Python package.
- **`ModuleNotFoundError` mentions the old name:** check the settings-module strings and both renamed directories. Generate a fresh output after fixing the template; editing the template does not update an existing generated project.
- **`KeyError: DJANGO_SECRET_KEY`:** set that variable in the shell or service running Django. Do not restore a shared hardcoded key to hide the error.
- **Output directory already exists:** choose another `--output-dir`. Do not overwrite an application you have started editing.

Once the minimal version works, add one option at a time and generate a new project to test it. If you later add Django HTML templates, remember that Cookiecutter and Django both use template delimiters; read Cookiecutter's [escaping guidance](https://cookiecutter.readthedocs.io/en/2.6.0/troubleshooting.html#i-m-having-trouble-generating-jinja-templates-from-jinja-templates) before copying them wholesale. A reusable template is useful only when its generated project works, not merely when its folder tree looks right.
