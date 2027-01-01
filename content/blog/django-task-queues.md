---
id: 166
created: '2026-12-25T12:00:00+00:00'
modified: '2027-01-01T12:30:00+00:00'
title: 'Django Task Queues: What 24 Open-Source Projects Use'
slug: django-task-queues
status: PB
description: "We read the source of 24 Django projects: 14 use Celery, 10 use RQ, Django Q2, Huey, cron or their own code. See what each one runs and how to choose."
level: INTERMEDIATE
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
Celery is the most common way to run background jobs in the well-known open-source Django projects we checked, but plenty use something else. We read the source code of 24 projects:

- **14 use Celery**, most often with Redis.
- **2 use RQ**, **1 uses Django Q2** and **1 uses Huey**.
- **3 run their own system**: Zulip, AWX and Sentry.
- **3 have no task queue**: one uses cron, one uses a management command that never stops, and one starts threads.
- **None use Django's built-in Tasks framework in their own code** yet. It arrived in Django 6.0, and 17 of the 24 are still on Django 5.2.

If you're choosing for your own project, skip to [which one to pick](#which-one-to-pick). If you use Celery, read [the setting that hides a bug](#the-celery-setting-that-hides-a-bug) first.

## What each project uses

These are the 24 projects in our list of [websites and apps built with Django](https://builtwithdjango.com/projects/#django-website-examples). We picked them because they're well known and their code is public, so this isn't a survey of all Django sites. Each link in the second column opens the line we read, at the commit we checked on December 22, 2026.

| Project | Runs jobs with | Jobs wait in |
|---|---|---|
| [Plane](https://builtwithdjango.com/projects/plane) | [Celery 5.5](https://github.com/makeplane/plane/blob/995d3e6ff89cfe9cf32e186e315a72d81544f040/apps/api/pyproject.toml#L21) | RabbitMQ |
| [Docs](https://builtwithdjango.com/projects/docs) | [Celery 5.6](https://github.com/suitenumerique/docs/blob/2f11e887679c330d09a327f9655ec64197459b01/src/backend/pyproject.toml#L29) | Redis |
| [Saleor](https://builtwithdjango.com/projects/saleor) | [Celery 5.6](https://github.com/saleor/saleor/blob/30e96205b5ec2045a8f298aea62f831a296eecfe/pyproject.toml#L77) | Your choice: Redis in the example, SQS supported |
| [pretix](https://builtwithdjango.com/projects/pretix) | [Celery 5.6](https://github.com/pretix/pretix/blob/b73cea601ad6fdefaea0c42937e35ca5ba82f7f7/pyproject.toml#L34) | Redis; other brokers log a warning |
| [pretalx](https://builtwithdjango.com/projects/pretalx) | [Celery 5.6](https://github.com/pretalx/pretalx/blob/4df507af0960c244b99fcb388c20e799cf01e7bb/pyproject.toml#L36) | Your choice: the docs assume Redis |
| [Python.org](https://builtwithdjango.com/projects/pythonorg) | [Celery 5.6](https://github.com/python/pythondotorg/blob/0348f6b3a05cf5ebc7df7a71e6b2697696c22358/pyproject.toml#L11) | Redis |
| [Read the Docs](https://builtwithdjango.com/projects/read-the-docs) | [Celery 5.7](https://github.com/readthedocs/readthedocs.org/blob/6c6cf410a1f87794bf95b59609057a065cb6a323/requirements/pip.txt#L29) | Redis |
| [KoboToolbox](https://builtwithdjango.com/projects/kobotoolbox) | [Celery 5.6](https://github.com/kobotoolbox/kpi/blob/329ae4540e4bfb14980a36b2dc3326f4e64f4788/dependencies/pip/requirements.txt#L48) | Redis |
| [GeoNode](https://builtwithdjango.com/projects/geonode) | [Celery 5.7](https://github.com/GeoNode/geonode/blob/34460a35b654e0c369e9e76cfe6ebf1fc66b9bcc/pyproject.toml#L38) | Redis in the sample config |
| [Weblate](https://builtwithdjango.com/projects/weblate) | [Celery 5.7](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/pyproject.toml#L131) | Redis |
| [Pontoon](https://builtwithdjango.com/projects/pontoon) | [Celery 5.4](https://github.com/mozilla/pontoon/blob/d328b1235e904143f49bf670428c1bfa4c48232f/requirements/1-prod.txt#L38) | RabbitMQ |
| [Paperless-ngx](https://builtwithdjango.com/projects/paperless-ngx) | [Celery 5.7](https://github.com/paperless-ngx/paperless-ngx/blob/37537671a24f47a4aba01801cea4b786d9a6337d/pyproject.toml#L22) | Redis |
| [MediaCMS](https://builtwithdjango.com/projects/mediacms) | [Celery 5.4](https://github.com/mediacms-io/mediacms/blob/bc09f24a3bd327d0750ee31f7ca8f061a1298669/requirements.txt#L10) | Redis |
| [wger](https://builtwithdjango.com/projects/wger) | [Celery 5.7](https://github.com/wger-project/wger/blob/0e1df97834d1cd933d7aeaf7bbd75b63780c233d/pyproject.toml#L31) | Redis |
| [NetBox](https://builtwithdjango.com/projects/netbox) | [RQ 2.12](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/requirements.txt#L36) | Redis |
| [CVAT](https://builtwithdjango.com/projects/cvat) | [RQ 1.16](https://github.com/cvat-ai/cvat/blob/598eb424c4638e27df158ab4099b51449865c169/cvat/requirements/base.txt#L294) | Redis |
| [InvenTree](https://builtwithdjango.com/projects/inventree) | [Django Q2 1.11](https://github.com/inventree/InvenTree/blob/ea8b54d468c98e6a775d5612c10ce648a20ec96c/src/backend/requirements.txt#L721) | The app's own database |
| [linkding](https://builtwithdjango.com/projects/linkding) | [Huey 3.5](https://github.com/sissbruecker/linkding/blob/33a9c58f57225a81d820ebd47bae653264fcbc59/pyproject.toml#L13) | A separate SQLite file |
| [Zulip](https://builtwithdjango.com/projects/zulip) | [Its own workers](https://github.com/zulip/zulip/blob/fb820785a965b67c4ba0fcc6a4632253eb3af7b3/zerver/lib/queue.py#L469) | RabbitMQ |
| [AWX](https://builtwithdjango.com/projects/awx) | [dispatcherd 2026.11](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/requirements/requirements.txt#L124) | Database rows; PostgreSQL `NOTIFY` wakes the workers |
| [Sentry](https://builtwithdjango.com/projects/sentry) | [taskbroker](https://github.com/getsentry/sentry/blob/1b18a43e6faad41ab2225c2570d27cf46e082fc4/pyproject.toml#L120) | Kafka, then [SQLite inside taskbroker](https://github.com/getsentry/taskbroker#high-level-overview) |
| [OpenStax](https://builtwithdjango.com/projects/openstax) | [django-crontab 0.7](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/requirements/base.txt#L11) | Nothing waits: cron runs commands |
| [Healthchecks](https://builtwithdjango.com/projects/healthchecks) | [No package](https://github.com/healthchecks/healthchecks/blob/54c16e9243a4e43a695ca24b1d547f266aa7fe17/hc/api/management/commands/sendalerts.py#L91) | A table in the app's own database |
| [Tandoor](https://builtwithdjango.com/projects/tandoor-dev) | [No package](https://github.com/TandoorRecipes/recipes/blob/ba2e2fa9c27687bbc3b56ce98c840a66458d64a5/cookbook/views/api.py#L3063) | Threads and an in-memory queue in the web process |

The code shows what a project ships, not how every company hosts it.

## Celery is the default, usually with Redis

Ten of the 14 Celery projects are set up for Redis. [Plane](https://github.com/makeplane/plane/blob/995d3e6ff89cfe9cf32e186e315a72d81544f040/apps/api/plane/settings/common.py#L392-L394) and [Pontoon](https://github.com/mozilla/pontoon/blob/d328b1235e904143f49bf670428c1bfa4c48232f/pontoon/settings/base.py#L83) use RabbitMQ. Saleor and pretalx let you choose, and both use Redis in their examples.

Celery doesn't have to do your scheduling too. Ten of the 14 use Celery beat for repeating jobs. pretix and pretalx use a `runperiodic` management command instead, and [pretalx's install guide](https://github.com/pretalx/pretalx/blob/4df507af0960c244b99fcb388c20e799cf01e7bb/doc/administrator/installation.rst#L228-L233) tells you to call it from cron.

Paperless-ngx is a good one to read if your jobs use a lot of memory. It [replaces the worker process after every task](https://github.com/paperless-ngx/paperless-ngx/blob/37537671a24f47a4aba01801cea4b786d9a6337d/src/paperless/settings/__init__.py#L731-L732). We cover its setup in our [comparison of Django document management systems](https://builtwithdjango.com/blog/django-document-management-systems).

## The Celery setting that hides a bug

In five of the Celery projects, the settings file runs tasks without a worker unless you change it: [pretix](https://github.com/pretix/pretix/blob/b73cea601ad6fdefaea0c42937e35ca5ba82f7f7/src/pretix/settings.py#L431), [pretalx](https://github.com/pretalx/pretalx/blob/4df507af0960c244b99fcb388c20e799cf01e7bb/src/pretalx/settings.py#L195-L202), [Saleor](https://github.com/saleor/saleor/blob/30e96205b5ec2045a8f298aea62f831a296eecfe/saleor/settings.py#L648), [Pontoon](https://github.com/mozilla/pontoon/blob/d328b1235e904143f49bf670428c1bfa4c48232f/pontoon/settings/base.py#L1106-L1108) and [GeoNode](https://github.com/GeoNode/geonode/blob/34460a35b654e0c369e9e76cfe6ebf1fc66b9bcc/geonode/settings.py#L1505-L1507). They switch on Celery's always-eager mode, which runs each task immediately inside the web request. (Pontoon uses the setting's older name, and GeoNode's sample `.env` file turns the mode off.) Saleor does it in one line:

```python
CELERY_TASK_ALWAYS_EAGER = not CELERY_BROKER_URL
```

That makes a project easy to try, because you don't need Redis on day one. But it can hide a bug until production. We queued a task that loads a row created in the same transaction, first in this mode and then with a real worker:

| What the code does | Always eager | Real worker |
|---|---|---|
| `delay()` inside `transaction.atomic()` | Works | `DoesNotExist` |
| `delay()`, then the transaction rolls back | Task runs | Task runs, `DoesNotExist` |
| `transaction.on_commit()` | Works | Works |

In the first two real-worker tests we kept the transaction open for three seconds, so the worker always got there first. In production it's a race, so the error comes and goes.

The fix is to queue the task after the commit:

```python
from functools import partial

from django.db import transaction

with transaction.atomic():
    order = Order.objects.create(customer=customer)
    transaction.on_commit(partial(send_receipt.delay, order.pk))
```

Celery's own docs say eager mode is [only an emulation of a worker](https://docs.celeryq.dev/en/stable/userguide/testing.html) and has "many discrepancies". Before you release, run your main flows once against a real worker.

## Four ways to queue jobs without Redis or RabbitMQ

**InvenTree uses Django Q2 with its own database.** Its settings set [`'orm': 'default'`](https://github.com/inventree/InvenTree/blob/ea8b54d468c98e6a775d5612c10ce648a20ec96c/src/backend/InvenTree/InvenTree/setting/worker.py#L64-L83), so jobs are rows in the main database. That choice matters more than it looks. When [Djass tested Django Q2](https://djass.dev/blog/django-q2) by killing a busy worker, the Redis setup lost 21 of 40 jobs. The database setup lost none, but ran four of them again, so make each job safe to repeat. (Djass and Built with Django have the same owner.)

**linkding uses Huey with a SQLite file.** The [whole setup](https://github.com/sissbruecker/linkding/blob/33a9c58f57225a81d820ebd47bae653264fcbc59/bookmarks/settings/base.py#L177-L196) is one settings block and one extra process, `python manage.py run_huey`. It [replaced django-background-tasks](https://github.com/sissbruecker/linkding/pull/657) in 2024. This suits a small app on one server.

**AWX keeps jobs as database rows and uses PostgreSQL to announce them.** It sends the messages with [`pg_notify`](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/awx/main/dispatch/config.py#L115-L121) through dispatcherd, a package that [started as part of AWX](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/requirements/requirements.in#L79).

**Healthchecks has no queue package at all.** Its [`sendalerts` command](https://github.com/healthchecks/healthchecks/blob/54c16e9243a4e43a695ca24b1d547f266aa7fe17/hc/api/management/commands/sendalerts.py#L91-L125) loops forever, looking for unprocessed rows in a table and sleeping for two seconds when there are none. It also uses short-lived threads to send email and delete stored files. For one or two kinds of job, a command like this can be all you need.

## A small job runner you can copy

This is the same idea as the Healthchecks command, cut down to one model and one command:

```python
# jobs/models.py
from django.db import models


class Job(models.Model):
    name = models.CharField(max_length=200)
    created = models.DateTimeField(auto_now_add=True)
    claimed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    finished_at = models.DateTimeField(null=True, blank=True)
```

```python
# jobs/management/commands/runjobs.py
import signal
import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from jobs.models import Job
from jobs.work import do_work


class Command(BaseCommand):
    help = "Run queued jobs until stopped"

    def handle(self, **options):
        self.stopping = False
        signal.signal(signal.SIGTERM, self.stop)
        signal.signal(signal.SIGINT, self.stop)
        while not self.stopping:
            if not self.run_one():
                time.sleep(2)

    def stop(self, signum, frame):
        self.stopping = True

    def run_one(self):
        job = Job.objects.filter(claimed_at=None).order_by("id").first()
        if job is None:
            return False
        claimed = Job.objects.filter(id=job.id, claimed_at=None).update(claimed_at=timezone.now())
        if claimed:
            do_work(job)
            Job.objects.filter(id=job.id).update(finished_at=timezone.now())
        return True
```

Put your own code in `do_work()`, in `jobs/work.py`. Add `jobs` to `INSTALLED_APPS`, then run `makemigrations jobs` and `migrate`. Queue a job with `Job.objects.create(name="...")`; if you do that inside a transaction, workers only see it after the commit. Run `python manage.py runjobs` as a separate process next to your web server.

The important line is the `update()` with `claimed_at=None` in its filter. Two workers can read the same job, but only one can change it from unclaimed to claimed. The other gets `0` back and moves on.

We ran 200 jobs with four workers on PostgreSQL 17, three times each way:

| How a worker claims a job | Jobs that ran more than once |
|---|---|
| Set `claimed_at`, then `job.save()` | 87, 85 and 71 of 200 |
| `filter(claimed_at=None).update(...)` | 0, 0 and 0 of 200 |

There's one weakness to plan for. When we killed a worker in the middle of a job, that job stayed claimed but never finished, and a restart didn't pick it up. Look for jobs with an old `claimed_at` and no `finished_at`, then decide whether each one is safe to run again. This version also has no retries, time limits or error handling: if `do_work()` raises an exception, the command stops and that job stays claimed. Once you need those, use a package.

## Different jobs need different time limits

The two RQ projects show why you might want more than one queue. NetBox has three by default, by priority: [high, default and low](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/netbox/core/management/commands/rqworker.py#L7).

CVAT has nine, by type of work, and [each has its own time limit](https://github.com/cvat-ai/cvat/blob/598eb424c4638e27df158ab4099b51449865c169/cvat/settings/base.py#L367-L412). A webhook gets 25 seconds. An automatic annotation job gets 24 hours. In its [Docker setup](https://github.com/cvat-ai/cvat/blob/598eb424c4638e27df158ab4099b51449865c169/docker-compose.yml#L136-L249), most queues also have their own worker, so one long annotation job can't hold up every webhook.

You can do the same with Celery. Start with two queues, one for quick jobs and one for slow ones.

Don't count on your web server to limit slow requests either. We tested [what Gunicorn's timeout stops and what it doesn't](https://builtwithdjango.com/blog/django-gunicorn-vs-uvicorn#gunicorns-timeout-may-not-do-what-you-think).

## Why nobody here uses Django Tasks yet

Django 6.0 added a [Tasks framework](https://docs.djangoproject.com/en/6.1/topics/tasks/) with a standard `@task` decorator and an `enqueue()` method. We found no import of it, or of its `django-tasks` backport, in the code of any of the 24. OpenStax does install the backport, because Wagtail 7.4 depends on it. OpenStax doesn't set a task backend, so Wagtail's tasks run immediately rather than in a worker.

Two likely reasons are visible in the code and docs. Only seven of the 24 are on Django 6.0 or newer. And Django ships the interface but not the worker: its built-in backends are for development and testing, so you still have to add a package that runs the jobs. Django's [ecosystem page](https://www.djangoproject.com/community/ecosystem/#tasks) lists django-tasks-db, django-tasks-rq and Huey.

It's still worth a look for a new project on Django 6, because you could change the backend later without rewriting every task.

We read the same 24 projects for their APIs too: see [which Django API frameworks they use](https://builtwithdjango.com/blog/django-api-frameworks).

## Which one to pick

- **You only have scheduled jobs:** use cron and a management command, as [OpenStax](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/openstax/settings/base.py#L478-L489) does. Our guide to a [scheduled CSV export](https://builtwithdjango.com/blog/django-csv-export-management-command) has a tested example.
- **You have one or two kinds of job and low volume:** a table and a command like the one above.
- **You want a real queue without running Redis:** Django Q2 with the database, like InvenTree. If everything runs on one server, Huey with SQLite, like linkding, also works.
- **You already run Redis and your jobs are simple:** RQ, like NetBox and CVAT.
- **You need chains of tasks, routing or several brokers, or want the most examples to learn from:** Celery. Fourteen of these projects show how to set it up.
- **You're starting on Django 6:** try the Tasks framework with a database backend, and test what happens when a worker dies.

Avoid threads for work you can't afford to lose. [Tandoor](https://github.com/TandoorRecipes/recipes/blob/ba2e2fa9c27687bbc3b56ce98c840a66458d64a5/cookbook/views/api.py#L3063) starts imports in a thread inside the web process, which needs no setup, but restarting the web server in the middle of an import would cut it off.

## Check any project yourself

This script lists the task queue packages in a repository you've cloned. It uses only the standard library:

```python
"""Print the task queue packages a repository depends on. Usage: python queue_scan.py path/to/repo"""
import re
import sys
from pathlib import Path

QUEUES = [
    "celery", "rq", "django-rq", "django-q2", "huey", "dramatiq", "procrastinate", "django-tasks",
    "django-tasks-db", "django-tasks-rq", "dispatcherd", "taskbroker-client", "django-crontab", "pika",
]
FILES = re.compile(r"(pyproject\.toml|setup\.cfg|setup\.py|Pipfile|requirements.*\.(txt|in))$")
SKIP = {"node_modules", ".git", ".venv", "venv", "tests", "docs"}

root = Path(sys.argv[1])
for path in sorted(root.rglob("*")):
    parts = path.relative_to(root).parts
    if not path.is_file() or SKIP & set(parts):
        continue
    if not (FILES.search(path.name) or (parts[-2:-1] == ("requirements",) and path.suffix in {".txt", ".in"})):
        continue
    for line in path.read_text(errors="replace").splitlines():
        # A package name at the start of a line, or right after an opening quote.
        match = re.match(r"""\s*["']?([A-Za-z0-9._-]+)""", line)
        name = re.sub(r"[-_.]+", "-", match[1]).lower() if match else ""
        if name in QUEUES:
            print(f"{path.relative_to(root)}: {line.strip().rstrip(',')}")
```

On NetBox it prints:

```
base_requirements.txt: django-rq
base_requirements.txt: rq<3.0
requirements.txt: django-rq==4.2.0
requirements.txt: rq==2.12.0
```

It reads dependency files only. It prints nothing for Healthchecks and Tandoor, so we read their code by hand. For the rest, we also checked the settings, because a dependency alone doesn't tell you where the jobs wait.

## How we tested

We used Django 6.1.4 and 5.2.20, Celery 5.7.0, Python 3.13 and PostgreSQL 17.12 on one Linux machine. The Celery worker used Celery's file-based broker rather than Redis, which doesn't affect when a transaction commits. The run where workers claimed jobs with `save()` was on Django 6.1.4 only. We didn't measure speed.
