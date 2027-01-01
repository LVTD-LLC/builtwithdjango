---
id: 2
created: '2022-01-27 19:00:02.487000+00:00'
modified: '2027-01-01T12:30:00+00:00'
title: 'How to Start a Django Project: Step-by-Step Setup with Poetry'
slug: basic-django-setup
status: PB
description: Start a new Django project with django-admin startproject. Quick venv and pip commands, what the trailing
  dot changes, then a tested Poetry setup with a homepage.
unsplashID: OVbeSXRk_9E
icon: image/upload/v1659728681/blog-post-icon-prod/f6xe0hgl4vijlur6xp9w.png
level: BEGINNER
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 4
  name: Poetry
  slug: poetry
- id: 5
  name: Pyenv
  slug: pyenv
author: 1
---

A new Django project needs an isolated Python environment, Django installed into it, and one `django-admin startproject` command. The quick start below does that with Python's built-in `venv` and `pip`. The rest of the guide uses Poetry to manage dependencies, then builds a template-backed homepage you can check in your browser.

This walkthrough was checked on Linux with Python 3.11, Poetry 2.5.3, and Django 5.2.20. Those are the tested versions, not a claim that they are the latest releases. The project deliberately stays on Django 5.2, the current long-term support series, which runs on Python 3.11; Django 6.x needs Python 3.12 or newer. This is a local learning setup, not a production deployment recipe.

## Quick start: create a Django project with venv and pip

If you only need a project to experiment in, these commands are enough. They use Python's built-in [`venv`](https://docs.python.org/3/library/venv.html) module and the shell syntax for Linux and macOS:

```bash
mkdir mysite
cd mysite
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install "django>=5.2.20,<5.3"
django-admin startproject mysite .
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Django's welcome page says **The install worked successfully! Congratulations!** The server also warns about unapplied migrations; that is expected until you run `python manage.py migrate`. Read [Decide on your user model before migrating](#decide-on-your-user-model-before-migrating) before you run it.

On Windows, Django's guide to [installing Django on Windows](https://docs.djangoproject.com/en/5.2/howto/windows/) creates the environment with `py -m venv` and activates it with the environment's `Scripts\activate.bat`; we did not test the Windows commands here. On Debian and Ubuntu, `python3.11 -m venv` can fail with "ensurepip is not available". The error names the fix: install the matching `python3.11-venv` package, then create the environment again.

### What the trailing dot changes

The final `.` in `django-admin startproject mysite .` tells Django to use the current directory. Leave it out and Django creates another `mysite/` directory for you, so the configuration package ends up one level deeper:

```text
With the dot:                Without the dot:
mysite/                      mysite/
├── manage.py                └── mysite/
└── mysite/                      ├── manage.py
    ├── __init__.py              └── mysite/
    ├── asgi.py                      ├── __init__.py
    ├── settings.py                  ├── asgi.py
    ├── urls.py                      ├── settings.py
    └── wsgi.py                      ├── urls.py
                                     └── wsgi.py
```

Both layouts work. Run `manage.py` commands from the directory that contains `manage.py`. In the layout without the dot, that means changing into the inner `mysite/` first. The `.venv` directory is left out of both trees.

The rest of this guide does the same job with Poetry, which records exact dependency versions in a lock file, and then adds a homepage with a test.

## Prerequisites

### Python and Pyenv

Install Python 3.11 before starting. You can use your operating system's Python installer or [Pyenv's installation instructions](https://github.com/pyenv/pyenv#installation) if you already manage multiple Python versions. Pyenv is optional: Poetry can use an installed interpreter directly.

The shell commands below use `python3.11`. If your installation exposes Python as `python` or `py -3.11`, check its version and use the full path to that interpreter in the `poetry env use` step. Native Windows installation and PowerShell commands were not tested for this walkthrough; follow the platform-specific instructions linked below rather than running the macOS Homebrew commands on Windows.

```bash
python3.11 --version
```

### Poetry

Follow the current [official Poetry installation instructions](https://python-poetry.org/docs/#installation), including their PATH setup for your operating system. Keep Poetry in its own environment rather than adding it as a dependency of this Django project. If you already have it installed, check:

```bash
poetry --version
```

Use Poetry 2.x for the configuration below. We tested 2.5.3. You do not need the optional shell plugin: every project command here uses `poetry run` explicitly.

## Setting up the Environment

Create a new, empty directory and enter it:

```bash
mkdir basic_django
cd basic_django
```

In that directory, create `pyproject.toml` with this complete configuration. It uses Poetry's documented [non-package mode](https://python-poetry.org/docs/basic-usage/#operating-modes): we want dependency management for a website, not a package to publish on PyPI.

```toml
[tool.poetry]
package-mode = false

[tool.poetry.dependencies]
python = ">=3.11,<3.12"
django = ">=5.2.20,<5.3"
```

The Python range deliberately matches our tested interpreter series. The Django range allows later 5.2 patch releases, while avoiding an automatic jump to a different feature release. If you choose another Python series, check [Django's supported Python versions](https://docs.djangoproject.com/en/5.2/faq/install/#what-python-version-can-i-use-with-django) and adjust the range as well as your selected interpreter.

Select the interpreter and install the dependencies:

```bash
poetry env use python3.11
poetry install
poetry run python -m django --version
```

Poetry creates `poetry.lock` during the first successful installation. Keep both `pyproject.toml` and `poetry.lock` in version control. The former declares permitted versions; the latter records the resolved dependencies. On a second checkout, `poetry install` uses the existing lock file. Use `poetry update django` when you intentionally want to resolve a newer permitted Django version, then check your app before committing the updated lock.

Now generate the Django project using the [documented startproject command](https://docs.djangoproject.com/en/5.2/ref/django-admin/#startproject):

```bash
poetry run django-admin startproject basic_django .
poetry run python manage.py check
```

The trailing dot places `manage.py` in the directory you already created. `basic_django/` inside it is the Python package containing settings and the root URL configuration. Run subsequent commands from the outer directory, alongside `manage.py`.

You should now have:

```text
basic_django/
├── basic_django/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── poetry.lock
└── pyproject.toml
```

### Decide on your user model before migrating

This tutorial does not create database-backed pages or run migrations. If you will follow our [custom user and authentication tutorial](/blog/user-authentication), do that before your first `migrate`: Django requires the custom user model to be configured at the start of the project. See [Django's custom-user guidance](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/#using-a-custom-user-model-when-starting-a-project).

If you deliberately choose Django's default user instead, you can run `poetry run python manage.py migrate` to create its initial database tables. Do not switch user models later by simply changing a setting on a populated database.

## Adding Static Pages

We will add a `pages` app and a homepage rendered by `TemplateView`. Here, “static page” means a page without a database query, not a static file served outside Django. The example follows Django's [URL/view/template workflow](https://docs.djangoproject.com/en/5.2/intro/tutorial03/) and [TemplateView documentation](https://docs.djangoproject.com/en/5.2/ref/class-based-views/base/#templateview).

```bash
poetry run python manage.py startapp pages
```

In `basic_django/settings.py`, add `"pages"` to the existing `INSTALLED_APPS` list. Keep the generated Django apps. In the existing `TEMPLATES` setting, change only its `DIRS` entry:

```python
"DIRS": [BASE_DIR / "templates"],
```

Keep `APP_DIRS`, the backend, and the generated context processors unchanged. `DIRS` adds a project-level template search location; it does not disable app-level template discovery.

Create the directories `templates/` and `templates/pages/` in your editor. Then save this as `templates/base.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Basic Django Project</title>
</head>
<body>
  {% block content %}{% endblock content %}
</body>
</html>
```

Save the child template as `templates/pages/home.html`:

```html
{% extends "base.html" %}

{% block content %}
  <h1>Hello, Django!</h1>
{% endblock content %}
```

Replace `pages/views.py` with:

```python
from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = "pages/home.html"
```

Create `pages/urls.py`:

```python
from django.urls import path

from .views import HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
]
```

Replace `basic_django/urls.py` with:

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("pages.urls")),
]
```

The empty prefix delegates the root path to `pages.urls`. It does not create a URL namespace. A request for `/` now reaches `HomeView`, which renders the child template inside `base.html`.

### Verify the homepage

Add this test to `pages/tests.py`:

```python
from django.test import SimpleTestCase
from django.urls import reverse


class HomePageTests(SimpleTestCase):
    def test_homepage(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello, Django!")
        self.assertTemplateUsed(response, "pages/home.html")
        self.assertTemplateUsed(response, "base.html")
```

`SimpleTestCase` is enough because this page does not query the database. Run the check and test before starting the development server:

```bash
poetry run python manage.py check
poetry run python manage.py test pages
poetry run python manage.py runserver
```

Open `http://127.0.0.1:8000/`. You should see **Hello, Django!**, not Django's initial welcome screen. Stop the server with Ctrl+C. If port 8000 is already in use, choose another port, for example `poetry run python manage.py runserver 8001`, and open that port instead. Do not stop another project's server to free it.

An unapplied-migrations warning is expected if you have deferred database setup for a custom user. The homepage test can still pass; admin and other database-backed features need their migrations before use. Django's development server is for local work, not production hosting. When you deploy, [choose between Gunicorn and Uvicorn](https://builtwithdjango.com/blog/django-gunicorn-vs-uvicorn).

### If a step fails

- **Poetry cannot find Python:** run `poetry env use` with the full path to your installed Python 3.11 interpreter. Check `poetry run python --version` before installing dependencies.
- **Poetry tries to install the website as a package:** check that `package-mode = false` is under `[tool.poetry]`, not `[tool.poetry.dependencies]`.
- **Django cannot import `pages.urls`:** confirm that you created `pages/urls.py`; `startapp` does not generate that file.
- **`TemplateDoesNotExist`:** check the file path is `templates/pages/home.html`, and that the existing `TEMPLATES` configuration includes `BASE_DIR / "templates"` in `DIRS`.
- **The welcome page still appears:** check the root `basic_django/urls.py` includes `pages.urls` and that you are visiting the server for this project.

## Conclusion

You now have a Poetry-managed Django project, a lock file, and a tested homepage. Keep using `poetry run` so commands resolve against this project's dependencies. No globally installed Django or activated shell is required.

Next, configure [user authentication](/blog/user-authentication) before your first migration if you want a custom user, put [environment-specific settings outside your code](/blog/env-vars), or add [pre-commit checks](/blog/improve-your-code-with-pre-commit). For template indentation, the [Django HTML formatter](/tools/format-html/) offers an example and a local djLint command; use the local option for private templates.

If you repeat this setup across projects, [create a minimal Django Cookiecutter](/blog/creating-django-cookiecutter) and verify its generated output before adding more options.

Want a first project task that doesn’t need a view? Add a product model and [write a Django command that exports its rows to CSV](/blog/django-csv-export-management-command).
