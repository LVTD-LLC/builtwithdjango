---
id: 163
created: '2026-12-18T13:00:00+00:00'
modified: '2026-12-18T13:00:00+00:00'
title: 'Django Document Management Systems: Paperless-ngx vs Mayan EDMS'
slug: django-document-management-systems
status: PB
description: "Paperless-ngx, Mayan EDMS and Papermerge compared from their source: Django pins, Celery setup, install path, license, and which is still Django."
level: INTERMEDIATE
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
If you want a self-hosted document management system built with Django, there are two to choose from in December 2026: **[Paperless-ngx](https://builtwithdjango.com/projects/paperless-ngx)** and **[Mayan EDMS](https://builtwithdjango.com/projects/mayan-edms)**. Paperless-ngx is a scan-it-and-find-it-later archive with a current Django pin and a very active project. Mayan EDMS is a larger workflow and records system, split into 91 Django apps and six classes of Celery worker.

**[Papermerge](https://builtwithdjango.com/projects/papermerge)** still appears in "Django document management" lists, but it isn't a Django app anymore. Version 3.2 used Django. From 3.3 on, its backend is FastAPI, SQLAlchemy and Alembic, and Django is no longer a dependency.

We checked all three on **December 18, 2026** against their latest releases. We read the dependency lists with the script at the end of this article. We read the Celery and search settings in each source tree. And we tried installing Mayan EDMS 4.12.2 from PyPI into fresh Python 3.12 and 3.13 environments. We did not run any of the three as a production service.

## At a glance

| | Paperless-ngx | Mayan EDMS | Papermerge |
|---|---|---|---|
| Latest release | v3.6.2, December 17, 2026 | 4.12.2, September 16, 2026 (PyPI) | 3.5.3, August 18, 2025 |
| Built with Django? | Yes | Yes | Until 3.2. FastAPI since 3.3 |
| Django pin | `django~=5.2.20` | `django==5.2.17` (exact) | none |
| License | GPL-3.0 | GPL-2.0-only | Apache-2.0 |
| Python | 3.11+ | 3.9+ | 3.13+ |
| Background work | Celery + Redis, one worker process by default | Celery, six worker classes (A to F) | Celery + Redis |
| Search | Tantivy | Whoosh by default; Elasticsearch and Django ORM backends included | n/a |
| Interface | Angular 22 app over a Django REST Framework API | Django templates (171 template files) | n/a |
| Size of the Django code | 3 apps, 53 migration files | 91 apps, 531 migration files | n/a |
| Documented install | Install script or Docker Compose | Docker Compose | Docker |

The release dates come from GitHub releases (Paperless-ngx, Papermerge) and PyPI (Mayan EDMS). Mayan's source lives on [GitLab](https://gitlab.com/mayan-edms/mayan-edms), and its GitHub repository is a read-only mirror. The app and migration counts come from the Paperless-ngx v3.6.2 source tree and the installed `mayan-edms` 4.12.2 package.

## Which one should you pick?

- **Pick Paperless-ngx** if you're archiving your own or a small office's paper: scan or email a document in, let OCR and auto-tagging file it, search it later. It has the most active community of the three (49,400+ GitHub stars, a release the day before we checked), and its Django pin is on the newest 5.2 patch release.
- **Pick Mayan EDMS** if documents move through a process: workflow states, metadata types, cabinets, check-out, signatures and redaction. It also supports LDAP sign-in (through django-auth-ldap) and has an OpenID Connect app, plus intake from email, watch folders, SANE scanners and web forms. You'll need to run more processes, and you should check which Django version you're running (see below).
- **Skip Papermerge** if your reason for choosing a Django DMS is to read, extend or contribute Django code. Its current code is a FastAPI application. It may still suit you as a product. Its last stable release is from August 2025, and there have been 3.6.0 alphas since.

If you want to customize the code, Paperless-ngx is much smaller: three Django apps instead of 91. Mayan's split into many small apps is a design choice, and it means a change usually touches one focused app. But you have far more of the system to learn before you can find that app.

## Paperless-ngx: a small Django core with a big frontend

Paperless-ngx's Django code is three apps: `documents`, `paperless` and `paperless_mail`. Most of what you see in the browser is a separate Angular application in `src-ui/` that talks to the Django REST Framework API. If you were expecting server-rendered Django views to customize, that's the wrong layer. Your Django changes go into the API, the consumer and the Celery tasks.

Two details in the [v3.6.2 Celery settings](https://github.com/paperless-ngx/paperless-ngx/blob/5741aca1e04327868606113588a61a10f35b3caa/src/paperless/settings/__init__.py#L724-L761) are worth borrowing for any Django project that processes uploaded files.

**Task messages are signed.** Paperless-ngx registers a ["signed-pickle" serializer](https://github.com/paperless-ngx/paperless-ngx/blob/5741aca1e04327868606113588a61a10f35b3caa/src/paperless/celery.py#L14-L28): pickle with an HMAC-SHA256 signature keyed on Django's `SECRET_KEY`. The code comment says why. A plain pickle message from an exposed Redis broker would be a remote code execution path. Workers accept only JSON or signed-pickle content. If your own Celery setup accepts pickle, this is the threat to think about.

**One task per worker process.** By default Paperless-ngx runs one worker (`PAPERLESS_TASK_WORKERS`, default `1`), replaces the worker process after every task (`CELERY_WORKER_MAX_TASKS_PER_CHILD = 1`), and stops tasks after 1,800 seconds (`PAPERLESS_WORKER_TIMEOUT`). Starting a new process for each task costs a little time, but memory from one large OCR job doesn't carry over into the next. If documents queue up and the server has spare CPU and memory, `PAPERLESS_TASK_WORKERS` is the setting to raise.

It also uses Django Channels with a Redis channel layer to push live status updates to the browser while a document is being processed. The [Docker Compose file for PostgreSQL with Tika](https://github.com/paperless-ngx/paperless-ngx/blob/5741aca1e04327868606113588a61a10f35b3caa/docker/compose/docker-compose.postgres-tika.yml) runs five services: Valkey as the broker, PostgreSQL 18, the Paperless-ngx web server, Gotenberg and Apache Tika (those last two handle Office documents and email). The [setup docs](https://github.com/paperless-ngx/paperless-ngx/blob/5741aca1e04327868606113588a61a10f35b3caa/docs/setup.md) recommend PostgreSQL for new installations and point most people to the install script or Docker Compose. Paperless-ngx isn't published on PyPI.

Document sharing uses django-guardian object permissions plus an owner check. We walked through that code in our [Django object-level permissions guide](https://builtwithdjango.com/blog/django-object-level-permissions).

## Mayan EDMS: 91 apps and six worker classes

Mayan EDMS is built from small Django apps. In the 4.12.2 package, `mayan/apps/` holds 91 apps with their own `apps.py`: `documents`, `ocr`, `document_states` (workflows), `cabinets`, `checkouts`, `redactions`, `document_signatures`, a dozen `source_*` apps for intake, and newer `file_metadata_ollama` and `file_metadata_openai` apps for extracting file metadata with a language model.

Its background work is the clearest difference from Paperless-ngx. Mayan defines six worker classes in `mayan/apps/task_manager/workers.py`, each with its own concurrency, memory limit and nice level:

| Worker | What the source says it runs |
|---|---|
| A | Latency-sensitive interactive tasks such as image generation |
| B | Interactive document, indexing, metadata and event tasks |
| C | Low-priority background, long-running and periodic tasks |
| D | Page content processing ("each task is long and their number grows with the page count") |
| E | Search index maintenance and periodic housekeeping |
| F | Per-file analysis such as file metadata extraction, malware scanning and signature verification |

Each app assigns its Celery queues to a worker. The `ocr` queue runs on worker B, and `ocr_slow` runs on worker D. So a backlog of long page-processing jobs doesn't block a user waiting for a thumbnail. Routing work to specialized queues like this is the kind of requirement that makes Celery worth its operational cost. [Djass's comparison of Django task queues](https://djass.dev/blog/django-background-tasks) draws the same line between Celery and lighter options like Django Q2.

### What happened when we installed it from PyPI

Mayan's [PyPI page](https://pypi.org/project/mayan-edms/4.12.2/) tells you to start with the official Docker Compose file. We wanted to know how far a plain `pip install` gets, because that's the path you'd take to read the code locally or run its tests.

On a clean Linux container (no extra system packages), `uv pip install mayan-edms==4.12.2` **failed on both Python 3.12 and 3.13**. `mayan-edms` depends on `django-auth-ldap` 5.3.0, which needs `python-ldap` 3.4.8. That had to be compiled, and the build stopped because the OpenLDAP development header `lber.h` was missing.

We then skipped `python-ldap` with a uv override and the install finished: Django 5.2.17, Celery 5.6.3, Django REST Framework 3.17.2 and 91 apps. Next we pointed `MAYAN_DATABASES` at a throwaway SQLite file and ran `mayan-edms.py check`. It crashed before Django could run any checks. The `signature_captures` app imports `cairosvg`, which needs the system Cairo library (`libcairo.so.2`).

Neither failure is a bug. A document system that renders pages, reads signatures and talks to LDAP needs system libraries. The official image ships them, and a bare Python environment doesn't. If you plan to work on Mayan's code outside Docker, install the OpenLDAP and SASL development headers and Cairo first. Otherwise, start from the Compose file the project recommends.

### Check the Django version you're running

The PyPI release of Mayan EDMS 4.12.2 pins **`django==5.2.17`** exactly. Since then, Django has shipped three security releases for the 5.2 series:

- [5.2.18](https://docs.djangoproject.com/en/dev/releases/5.2.18/) on October 6, 2026
- [5.2.19](https://docs.djangoproject.com/en/dev/releases/5.2.19/) on November 3, 2026
- [5.2.20](https://docs.djangoproject.com/en/dev/releases/5.2.20/) on December 2, 2026, which fixes two issues Django rated "high" severity

Because the pin is exact, a pip-based Mayan install won't pick up those fixes. We didn't inspect the Docker image (the `v4.12.2` tag on Docker Hub was pushed September 17, 2026). Run `pip show django` inside your Mayan container to see what it has. Then decide whether to wait for a new Mayan release or to test a newer Django 5.2 patch yourself.

Paperless-ngx v3.6.2 pins `django~=5.2.20`, so it already includes those fixes.

## Papermerge: from Django to FastAPI

Papermerge's history explains why it still shows up in Django lists. Papermerge 2.x was a Django application. In [version 3.2](https://github.com/papermerge/papermerge-core/blob/3.2/pyproject.toml) (April 2024), Django `^4.1` and FastAPI `^0.109.2` shipped side by side, with SQLAlchemy already in the dependencies. In [the 3.3 tag](https://github.com/papermerge/papermerge-core/blob/d2123edaae6715d83844cbb5649aaebbca1258c6/pyproject.toml) (December 2024), Django is gone. The development server is `fastapi dev papermerge/app.py`, and migrations run with `alembic upgrade head`.

We searched the 3.5.3 source tree: no file path contains "django", and its schema history is 18 Alembic revisions instead of Django migrations. Our [Papermerge listing](https://builtwithdjango.com/projects/papermerge) describes the project from its Django years. The `papermerge-core` package on PyPI is still stuck at 2.1.5 (Python 3.8 to 3.10), so install current versions from the project's Docker images, not pip.

## Reproduce the dependency check

This script uses only the Python standard library. It reads Paperless-ngx's and Papermerge's `pyproject.toml` at a release tag on GitHub, and Mayan's dependency list from PyPI, then prints the framework, queue and search pins. Change the tags to check a newer release.

```python
import json
import re
import urllib.request

RAW = "https://raw.githubusercontent.com/{repo}/{tag}/pyproject.toml"
WATCH = ("django", "celery", "fastapi", "sqlalchemy", "alembic", "redis", "channels", "whoosh", "tantivy")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "dms-stack-check"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def pins_from_pyproject(text):
    found = {}
    for line in text.splitlines():
        # PEP 621 list entry: "django~=5.2.20",
        match = re.match(r'\s*"([A-Za-z0-9_.\-]+)(\[[^\]]*\])?\s*([^";]*)', line)
        if match and match.group(1).lower() in WATCH:
            found.setdefault(match.group(1).lower(), match.group(3).strip() or "(any)")
        # Poetry table entry: django = "^4.1"
        match = re.match(r'\s*([A-Za-z0-9_.\-]+)\s*=\s*"([^"]+)"', line)
        if match and match.group(1).lower() in WATCH:
            found.setdefault(match.group(1).lower(), match.group(2))
    python = re.search(r'requires-python\s*=\s*"([^"]+)"', text) or re.search(r'^python\s*=\s*"([^"]+)"', text, re.M)
    return found, python.group(1) if python else "?"


def pins_from_pypi(package, version):
    info = json.loads(fetch(f"https://pypi.org/pypi/{package}/{version}/json"))["info"]
    found = {}
    for requirement in info["requires_dist"] or []:
        match = re.match(r"([A-Za-z0-9_.\-]+)(\[[^\]]*\])?\s*(.*)", requirement)
        if match.group(1).lower() in WATCH:
            found.setdefault(match.group(1).lower(), match.group(3).split(";")[0].strip() or "(any)")
    return found, info["requires_python"]


def show(name, found, python):
    print(f"{name}  (Python {python})")
    for package in WATCH:
        if package in found:
            print(f"  {package:<11}{found[package]}")
    if "django" not in found:
        print("  django     not a dependency")
    print()


show("Paperless-ngx v3.6.2", *pins_from_pyproject(fetch(RAW.format(repo="paperless-ngx/paperless-ngx", tag="v3.6.2"))))
show("Mayan EDMS 4.12.2", *pins_from_pypi("mayan-edms", "4.12.2"))
show("Papermerge 3.2", *pins_from_pyproject(fetch(RAW.format(repo="papermerge/papermerge-core", tag="3.2"))))
show("Papermerge 3.5.3", *pins_from_pyproject(fetch(RAW.format(repo="papermerge/papermerge-core", tag="3.5.3"))))
```

Output on December 18, 2026 (Python 3.13.5):

```text
Paperless-ngx v3.6.2  (Python >=3.11)
  django     ~=5.2.20
  celery     ~=5.7.0
  redis      ~=6.4.0
  channels   ~=4.2
  tantivy    ~=0.27.0

Mayan EDMS 4.12.2  (Python >=3.9)
  django     ==5.2.17
  celery     ==5.6.3
  whoosh     ==2.7.4

Papermerge 3.2  (Python >=3.8, <4.0)
  django     ^4.1
  fastapi    ^0.109.2
  sqlalchemy ^2.0.24
  redis      ^4.3.3

Papermerge 3.5.3  (Python >=3.13,<4)
  celery     (>=5.2)
  fastapi    >=0.115
  sqlalchemy >=2.0
  alembic    >=1.13.3
  redis      (>=5.2, <6)
  django     not a dependency
```

The parser is deliberately simple: it reads only the lines it needs, so it skips dependencies written as inline tables (such as Papermerge 3.2's Celery entry). It's meant for a quick check, not as a general `pyproject.toml` parser.

## FAQ

### Is Paperless-ngx built with Django?

Yes. The backend is Django 5.2 with Django REST Framework, Celery and Django Channels. The interface is a separate Angular application that calls the Django API.

### Can I install Paperless-ngx or Mayan EDMS with pip?

Paperless-ngx isn't on PyPI. Its documentation offers an install script, Docker Compose, or a bare-metal install on Linux with a list of system packages to install first. Mayan EDMS is on PyPI, but in our test a clean environment needed the OpenLDAP headers to build `python-ldap` and the Cairo library at runtime. Both projects recommend Docker Compose.

### Is Papermerge a Django project?

Not anymore. Papermerge 3.2 was the last release with Django as a dependency. Since 3.3 its backend is FastAPI with SQLAlchemy and Alembic.

### Which Django document management system is best for a small office?

For scanning, OCR and search with little setup, Paperless-ngx. Choose Mayan EDMS when you need workflow states, metadata schemas, check-out or LDAP sign-in, and can run its separate worker processes.

Want more real Django codebases to read before you choose? Browse the [Django projects directory](https://builtwithdjango.com/projects/).
