---
id: 11
created: '2024-08-06 08:39:55.810329+00:00'
modified: '2027-01-02 09:30:00+00:00'
title: 'Django Environment Variables: django-environ and .env Setup'
slug: env-vars
status: PB
description: 'Load a .env file in Django with django-environ: parse DEBUG as a boolean, require SECRET_KEY, let deployment variables win, and keep secrets out of Git.'
unsplashID: Led9c1SSNFo
icon: image/upload/v1722933596/blog-post-icon-prod/gmvwabnxdcbg99nhtrua.png
level: BEGINNER
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 6
  name: git
  slug: git
- id: 7
  name: Github
  slug: github
author: 1
---
## Keep configuration out of your code

Environment variables let one Django codebase use different settings locally and in production. Here we'll load a local `.env` file with `django-environ`, parse `DEBUG` as a boolean, and require a secret key without putting it in `settings.py`.

**Corrected October 23, 2026:** the earlier version recommended `overwrite=True` for every setup. That makes file values replace existing process environment variables, not merely “refresh” them. A development `.env` could then replace production configuration. Keep the default precedence unless you deliberately want the file to win.

On January 2, 2027 we ran the steps again with Python 3.13, Django 5.2.20 and 6.1.4, and django-environ 0.14.0. We also added [mistakes that don't raise an error](#env-mistakes-that-dont-raise-an-error), [a comparison with python-dotenv and python-decouple](#django-environ-vs-python-dotenv-vs-python-decouple) and [what 24 open-source projects use](#what-24-open-source-django-projects-use).

The walkthrough continues from a working project such as [basic Django setup](/blog/basic-django-setup). The [original tutorial PR](https://github.com/builtwithdjango/basic-django/pull/5/files) is historical; use the corrected steps below.

## 1. Install the reader and exclude local secrets

From the directory containing `manage.py`:

```bash
poetry add django-environ
```

Before creating a real secret file, add these entries to your project's `.gitignore`:

```gitignore
.env
.env.*
!.env.example
```

Keep `.env.example` limited to variable names and harmless placeholders so teammates know what to configure. Check your existing tracking state: `.gitignore` does not remove files already committed. If a credential reached Git or a public log, revoke or rotate it with the relevant provider; deleting the file is not enough. See [setting up version control](/blog/django-version-control) for the repository basics.

## 2. Create a development-only .env

Create `.env` beside `manage.py`:

```env
DEBUG=True
# Placeholder only: replace with a newly generated key before use.
SECRET_KEY=replace-with-a-new-random-development-key
```

Generate a URL-safe random key locally. It never contains `$`, which django-environ treats as [a reference to another variable](#a-value-that-starts-with-a-dollar-sign):

```bash
poetry run python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copy the result into `SECRET_KEY`. Write `NAME=value` with no spaces around `=`, and keep comments on their own lines. Do not share the output or reuse the placeholder. The [Django secret key tool](/tools/django-secret/) also offers development-key generation and production rotation guidance. Existing applications need a rotation plan, not an automatic new key on every restart.

## 3. Read the file without replacing deployment settings

In `settings.py`, keep your existing `BASE_DIR` definition. After it, add the reader and replace the existing `DEBUG` and `SECRET_KEY` assignments:

```python
import environ

# BASE_DIR is already defined above this block.
env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

DEBUG = env.bool("DEBUG", default=False)
SECRET_KEY = env("SECRET_KEY")
```

Django's generated `BASE_DIR` is a `pathlib.Path`. If your older project uses a string, pass `os.path.join(BASE_DIR, ".env")` instead.

With the [documented default precedence](https://django-environ.readthedocs.io/en/stable/api.html#environ.Env.read_env), an existing process variable wins over the same name in `.env`. For example, a platform-provided `DEBUG=False` stays false even if the file says `DEBUG=True`. `env.bool()` parses the value rather than treating the nonempty string `"False"` as true.

If `DEBUG` is absent from both places, it defaults to false. If `SECRET_KEY` is missing, Django raises `ImproperlyConfigured` instead of silently using a shared fallback. A missing `.env` does not stop this setup when the required variables are supplied by the deployment environment.

Only use [explicit file overrides](https://django-environ.readthedocs.io/en/stable/tips.html#overwriting-existing-environment-values-from-env-files) when that is your intended policy. After changing `.env`, stop the process that reads it and start it again. The automatic reload in `runserver` keeps the old values.

## 4. Add a database URL and a list of hosts

`env.db()` turns one URL into the dictionary Django expects, and `env.list()` splits a value on commas. Replace the existing `DATABASES` and `ALLOWED_HOSTS` in `settings.py`:

```python
DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
}
ALLOWED_HOSTS = [host.strip() for host in env.list("ALLOWED_HOSTS", default=[])]
```

Without `DATABASE_URL`, this keeps the SQLite file that `startproject` set up. (If your `BASE_DIR` is a string, use `os.path.join` here too.) If production must never fall back to SQLite, remove the default so a missing variable stops Django. To use PostgreSQL, install `psycopg` and set both values where you deploy:

```env
DATABASE_URL=postgres://app:p%40ss%2Fword@db.example.com:5432/shop
ALLOWED_HOSTS=example.com,www.example.com
```

The password in that URL is `p@ss/word`. Characters with a meaning in URLs need percent-encoding. An unencoded `/` or `?` can fail with `Port could not be cast to integer value as '…'`, which shows the start of your password, or silently produce the wrong host and database name. This prints the encoded form without putting the password in your shell history:

```bash
python -c "from getpass import getpass; from urllib.parse import quote; print(quote(getpass(), safe=''))"
```

The `strip()` matters too. `env.list()` keeps the space in `example.com, www.example.com`, and Django then answers requests for `www.example.com` with a 400 error.

## 5. Check the result without printing secrets

From your project root, run:

```bash
poetry run python manage.py check
poetry run python manage.py shell -c "from django.conf import settings; print('DEBUG:', settings.DEBUG); print('SECRET_KEY configured:', bool(settings.SECRET_KEY))"
git check-ignore .env
git ls-files -- .env
```

The two Git commands need a repository, so run `git init` first if you don't have one. For the development file above and no process override, expect `DEBUG: True` and `SECRET_KEY configured: True`. `git check-ignore` should report `.env`; `git ls-files` should print nothing. If Git already tracks it, stop and resolve the tracked secret before committing. Do not print the actual key to debug configuration.

You can now use `poetry run python manage.py runserver` locally. In production, supply a distinct secret through your deployment's protected configuration, keep `DEBUG=False`, and set the correct `ALLOWED_HOSTS`. Run `python manage.py check --deploy` using the production settings and address its findings; this tutorial is not a complete production settings file.

A `.env` file is **plain text, not encryption or a security guarantee**. Keep it out of public/static directories and container images, limit who can read it, and avoid exposing secrets through logs or error pages. Continue with Django's [deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/) before deploying.

## .env mistakes that don't raise an error

Each line below loads without an exception in django-environ 0.14.0, but not with the value you probably meant.

| Line in `.env` | What your settings get |
| --- | --- |
| `DEBUG = True` | Nothing. Spaces around `=` make the line invalid, so the default is used if you gave one. The only sign is an `Invalid line` warning. |
| `USE_TLS=True  # mail` | `env.bool("USE_TLS")` is `False`, because the comment is part of the value. |
| `USE_TLS=enabled` | `False`. Only `true`, `on`, `ok`, `y`, `yes` (in any case) and nonzero whole numbers count as true. |
| `SECRET_KEY=` | An empty string. The variable exists, so django-environ doesn't report it as missing. Django raises an error when it first uses an empty `SECRET_KEY`, but `manage.py check` still passes, and an empty API key gets no error at all. |

For `DEBUG`, falling back to `False` is the safe direction. For a setting such as `SECURE_SSL_REDIRECT` it isn't: a typo switches the protection off. Healthchecks [stops with an error](https://github.com/healthchecks/healthchecks/blob/54c16e9243a4e43a695ca24b1d547f266aa7fe17/hc/settings.py#L25-L30) unless a value is `True`, `False` or empty. The same idea with django-environ:

```python
from django.core.exceptions import ImproperlyConfigured


def strict_bool(name, default):
    value = env.str(name, default=str(default)).lower()
    if value not in ("true", "false"):
        raise ImproperlyConfigured(f"{name} must be True or False")
    return value == "true"


SECURE_SSL_REDIRECT = strict_bool("SECURE_SSL_REDIRECT", default=not DEBUG)
```

This catches bad values, not skipped lines or misspelled names. If a proxy or hosting platform handles HTTPS for you, set up [`SECURE_PROXY_SSL_HEADER`](https://docs.djangoproject.com/en/5.2/ref/settings/#secure-proxy-ssl-header) correctly first, or `SECURE_SSL_REDIRECT` can cause an endless redirect.

`read_env()` also accepts `parse_comments=True`, which removes comments at the end of a line. In 0.14.0 it cuts at the first `#` even inside double quotes: `abc#def` becomes `abc` and `"abc#def"` becomes `"abc`. Only single quotes protect the value.

### A value that starts with a dollar sign

django-environ reads `$NAME` as "use the value of `NAME`". A secret that happens to start with `$` is looked up as another variable, and single quotes around it don't help:

```env
SECRET_KEY='$ecret123'
```

- `env("SECRET_KEY")` raises `Set the ecret123 environment variable`, which puts part of your secret in the error.
- `env("SECRET_KEY", default="dev-only")` returns `dev-only` without an error. Your real key is ignored and the site runs on the fallback.

This can happen with a real key: Django's own `get_random_secret_key()` picks from 50 characters and one of them is `$`, so about 1 key in 50 starts with it. Use the `token_urlsafe` command above, or read that one variable with `os.environ["SECRET_KEY"]`, which returns it unchanged. If you must keep such a value, set `env.escape_proxy = True` and write `\$ecret123`.

The [django-environ documentation](https://django-environ.readthedocs.io/en/stable/tips.html#proxy-value) says you turn this lookup on with `interpolate=True`. In version 0.14.0, the latest on PyPI when we tested, it happens without that option, and `interpolate=False` didn't stop it.

## django-environ vs python-dotenv vs python-decouple

All three let a variable from the real environment win over the same name in `.env`. They differ in what they do with the value. We loaded one file with django-environ 0.14.0, python-dotenv 1.2.5 and python-decouple 3.8:

| | django-environ | python-dotenv | python-decouple |
| --- | --- | --- | --- |
| What you get | Typed values, database and cache URLs | Strings in `os.environ` | Typed values through `cast=` |
| `DEBUG=True  # note` | `False` as a boolean, no error | `"True"`, comment removed | `ValueError` as a boolean |
| `NAME = value` | Line skipped | Works | Works |
| `export NAME=value` | Works | Works | Not found |
| `KEY=$ecret123` | Looked up as a variable | `$ecret123` | `$ecret123` |
| `KEY=pa${NAME}x` | Unchanged | `${NAME}` is replaced, even in single quotes | Unchanged |
| `a.com, b.com` as a list | Keeps the space | You split it | `Csv()` removes the space |
| Other code can read it from `os.environ` | Yes | Yes | No |

**Choose django-environ** if you want `DATABASE_URL` and typed settings from one package. Keep the `$` rule in mind.

**Choose python-decouple** if you'd rather have an error than a wrong boolean. Add `dj-database-url` for database URLs. Libraries that read `os.environ` themselves won't see values from its `.env` file.

**Choose python-dotenv** if other tools need the same variables, or you only want the file loaded. You convert the types yourself, and `bool(os.environ["DEBUG"])` is `True` for the text `False`, so compare strings instead: `os.environ.get("DEBUG") == "True"`.

## What 24 open-source Django projects use

We read the settings code of the [24 open-source projects](/projects/packages/) we track, at fixed commits from December 2026. We didn't run them.

| Settings reader | Projects |
| --- | --- |
| django-environ | 2: [wger](https://github.com/wger-project/wger/blob/0e1df97834d1cd933d7aeaf7bbd75b63780c233d/settings/main.py#L35), [KoboToolbox](https://github.com/kobotoolbox/kpi/blob/329ae4540e4bfb14980a36b2dc3326f4e64f4788/kobo/settings/base.py#L22) |
| python-dotenv | 4: [Tandoor](https://github.com/TandoorRecipes/recipes/blob/ba2e2fa9c27687bbc3b56ce98c840a66458d64a5/recipes/settings.py#L85), [OpenStax](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/openstax/settings/base.py#L15), [Pontoon](https://github.com/mozilla/pontoon/blob/d328b1235e904143f49bf670428c1bfa4c48232f/pontoon/wsgi.py#L16), [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx/blob/37537671a24f47a4aba01801cea4b786d9a6337d/src/paperless/settings/__init__.py#L40) |
| python-decouple | 1: [Python.org](https://github.com/python/pythondotorg/blob/0348f6b3a05cf5ebc7df7a71e6b2697696c22358/pydotorg/settings/base.py#L7) |
| django-configurations | 1: [Docs](https://github.com/suitenumerique/docs/blob/2f11e887679c330d09a327f9655ec64197459b01/src/backend/impress/settings.py#L22) |
| Dynaconf | 1: [AWX](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/awx/settings/functions.py#L3) |
| None of these | 15, including [Healthchecks](/projects/healthchecks), [Saleor](/projects/saleor), [NetBox](/projects/netbox) and [Zulip](/projects/zulip) |

So most use none of these packages. Many call `os.environ` or `os.getenv` directly or through a small helper, and some, such as NetBox and Zulip, mainly use their own configuration files. Paperless-ngx uses python-dotenv to read `paperless.conf` rather than `.env`. InvenTree isn't counted because it only reads a version file with it. Six of the 24 use `dj-database-url` for the database: Plane, Docs, Saleor, Python.org, GeoNode and Pontoon.

Neither project on django-environ calls `read_env()`. They use it to convert types and expect the variables to be set already. That's a good model for production: treat `.env` as a local convenience, and make the settings work without it.
