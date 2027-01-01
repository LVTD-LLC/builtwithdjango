---
id: 170
created: '2027-01-01T12:30:00+00:00'
modified: '2027-01-01T12:30:00+00:00'
title: 'Gunicorn vs Uvicorn for Django: Which One Should You Run?'
slug: django-gunicorn-vs-uvicorn
status: PB
description: "Run Gunicorn with threads unless your Django site needs streaming or WebSockets. What changed when we tested both, and what 24 open-source projects use."
level: INTERMEDIATE
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
For most Django sites, run Gunicorn with a few threads:

```bash
gunicorn config.wsgi --workers 3 --threads 4
```

Choose Uvicorn, or Gunicorn's own ASGI worker, if your site holds connections open: WebSockets, live updates, AI answers that appear word by word. They also help if your views are `async` and spend most of their time waiting for other services.

We tested both with Django 6.1.4 and 5.2.20, and read how 24 open-source Django projects start their servers. 19 of the 24 run Django the traditional way, through WSGI.

## The difference in one minute

Django can talk to a web server in two ways. Your project has a file for each:

- **WSGI** (`wsgi.py`): each request takes a worker process or thread until it's finished. Gunicorn works this way by default.
- **ASGI** (`asgi.py`): one process can keep many requests open while they wait. Uvicorn only works this way.

So the real choice is WSGI or ASGI. Gunicorn can now do both: version 24 added an ASGI worker, and [25.1 marked it stable](https://gunicorn.org/news/#2510-2026-02-13). You can switch to ASGI without leaving Gunicorn.

## What happens with 20 slow requests

We sent 20 requests at once to a view that waits for one second. Each server had one process.

| Server | Normal view | `async` view |
|---|---|---|
| Gunicorn, default | 20 seconds | 20 seconds |
| Gunicorn, `--threads 4` | 5 seconds | 5 seconds |
| Uvicorn | 1 second | 1 second |
| Gunicorn, `-k asgi` | 1 second | 1 second |

Two results stand out.

**Normal views got faster under ASGI too.** Django gives each ASGI request its own thread for normal code, so 20 requests at the same time got 20 threads. One request on its own isn't any faster. That looks like a free win, but it causes the database problem in the next section.

**An `async` view gains nothing on Gunicorn's default setup.** It runs, but it still holds the worker for the whole second.

ASGI also has a trap of its own. If you call something slow inside an `async` view without `await`, such as `time.sleep()` or `requests.get()`, everything else in that process stops. Five requests to a view like that took five seconds on Uvicorn and two on Gunicorn with four threads.

## ASGI can use up your database connections

With Gunicorn, workers × threads is also the most connections Django opens to one database. Three workers with four threads can't use more than 12. Under ASGI, there's no such limit unless you set one.

We sent 150 requests at once to a view with a one-second query. PostgreSQL had its default limit of 100 connections.

| Server | Worked | Failed | Time | Most connections |
|---|---|---|---|---|
| Gunicorn, 4 threads | 150 | 0 | 38 seconds | 4 |
| Uvicorn | 100 | 50 | 2 seconds | 100 (the limit) |
| Uvicorn with a pool of 10 | 150 | 0 | 15 seconds | 10 |

The 50 failures were error 500 pages, with `too many clients already` in the log. Gunicorn was slow, but everyone got an answer.

If you move to ASGI with PostgreSQL, turn on Django's [connection pool](https://docs.djangoproject.com/en/6.1/ref/databases/#connection-pool) at the same time. Install `psycopg[pool]` and set a maximum:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "shop",
        "CONN_MAX_AGE": 0,
        "OPTIONS": {"pool": {"max_size": 10}},
    }
}
```

Each process gets its own pool, so two processes can open 20 connections.

A pool makes requests wait in line, but by default only for 30 seconds. When we sent 400 of these requests to one process, about 100 of them failed.

`CONN_MAX_AGE` has to be 0 here, or Django raises an error. Without a pool it should be 0 under ASGI as well, as [Django's docs say](https://docs.djangoproject.com/en/6.1/ref/databases/#persistent-connections). We set it to 60 to see what happens, and sent 200 requests one after another. Gunicorn with threads reused a single connection in a shorter run of 30. The ASGI servers still had between 12 and 35 open at the end.

## Streaming breaks when you switch

A streaming view has to match the server. This one is for ASGI:

```python
import asyncio

from django.http import StreamingHttpResponse


async def ticks():
    for number in range(4):
        yield f"data: {number}\n\n"
        await asyncio.sleep(1)


async def events(request):
    return StreamingHttpResponse(ticks(), content_type="text/event-stream")
```

On Uvicorn, the first line arrives right away. On Gunicorn with WSGI, nothing arrives for four seconds, and then all of it comes at once. A normal generator with `time.sleep()` does the opposite: it streams on WSGI and arrives in one piece on ASGI.

You won't get an error, only a warning in the log that says `StreamingHttpResponse must consume ... iterators`. Before you switch, search your code for `StreamingHttpResponse` and [change each generator to match](https://docs.djangoproject.com/en/6.1/ref/request-response/#streaminghttpresponse-objects).

Open streams are also the best reason to use ASGI. Four of them filled our four Gunicorn threads, and the next visitor waited 3.6 seconds for a simple page. With 50 open on Uvicorn, that page took about 0.01 seconds.

### Let go of the database before you stream

There's a catch if you use a connection pool. Once a view has run a query, it keeps that connection until the stream ends, even if it never uses it again. We opened ten streams that each ran one query at the start, with a pool of 10. The next page that needed the database waited seven seconds, until the streams finished.

Do your queries first, then give the connection back:

```python
from asgiref.sync import sync_to_async
from django.db import close_old_connections


async def account_events(request):
    user = await request.auser()
    await sync_to_async(close_old_connections)()
    return StreamingHttpResponse(ticks(), content_type="text/event-stream")
```

With that line, the next page took 0.01 seconds. It works because `CONN_MAX_AGE` is 0. Don't use `sync_to_async(connection.close)()` instead: it looks right, but every stream in our test failed with an error 500. If the stream itself runs queries, it takes a connection again.

## Gunicorn's timeout may not do what you think

Gunicorn has a 30-second `--timeout`, and many people expect it to stop any slow request. We set it to two seconds and called a view that takes six:

| Server | Result |
|---|---|
| Gunicorn, default worker | Stopped after about 3 seconds, error 500 |
| Gunicorn, `--threads 4` | Finished after 6 seconds |
| Gunicorn, `-k asgi` | Finished after 6 seconds |
| Uvicorn (no option to stop slow requests) | Finished after 6 seconds |

With threads or ASGI, the timeout [only checks that the worker process is alive](https://gunicorn.org/reference/settings/#timeout). There's one exception: if an `async` view blocks without `await`, Gunicorn's ASGI worker can't report back in time. Gunicorn then kills it, along with every other request in that process.

So set time limits where the waiting happens: on calls to other services, and on database queries.

This can matter for correctness too. [pretix](https://builtwithdjango.com/projects/pretix), a ticket shop, has [locking code that relies on Gunicorn](https://github.com/pretix/pretix/blob/b73cea601ad6fdefaea0c42937e35ca5ba82f7f7/src/pretix/base/services/locking.py#L39-L43) killing requests that take too long. It runs the default worker, where that works. Adding `--threads` would quietly remove that protection.

Work that takes minutes doesn't belong in a request on either server. [Djass's guide to async views and background tasks](https://djass.dev/blog/django-async-views-vs-background-tasks) explains why: an async view can be cancelled when the visitor leaves. We also looked at [which task queues Django projects use](https://builtwithdjango.com/blog/django-task-queues).

## What 24 open-source projects run

We read the start commands of the 24 projects in our list of [websites and apps built with Django](https://builtwithdjango.com/projects/#django-website-examples), at the versions we saved on December 22, 2026. Each name links to the line we used.

| Server | Projects |
|---|---|
| Gunicorn, WSGI (11) | [Healthchecks](https://github.com/healthchecks/healthchecks/blob/54c16e9243a4e43a695ca24b1d547f266aa7fe17/docker/run.sh#L27), [InvenTree](https://github.com/inventree/InvenTree/blob/ea8b54d468c98e6a775d5612c10ce648a20ec96c/contrib/container/Dockerfile#L160), [MediaCMS](https://github.com/mediacms-io/mediacms/blob/bc09f24a3bd327d0750ee31f7ca8f061a1298669/deploy/docker/supervisord/supervisord-gunicorn.conf#L2), [NetBox](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/contrib/netbox.service#L16), [Pontoon](https://github.com/mozilla/pontoon/blob/d328b1235e904143f49bf670428c1bfa4c48232f/docker/Dockerfile-mozcloud#L155-L163), [pretalx](https://github.com/pretalx/pretalx/blob/4df507af0960c244b99fcb388c20e799cf01e7bb/doc/administrator/installation.rst#L174-L177), [pretix](https://github.com/pretix/pretix/blob/b73cea601ad6fdefaea0c42937e35ca5ba82f7f7/deployment/docker/pretix.bash#L35-L42), [Python.org](https://github.com/python/pythondotorg/blob/0348f6b3a05cf5ebc7df7a71e6b2697696c22358/Procfile#L2), [Read the Docs](https://github.com/readthedocs/readthedocs.org/blob/6c6cf410a1f87794bf95b59609057a065cb6a323/requirements/pip.in#L126)*, [Tandoor](https://github.com/TandoorRecipes/recipes/blob/ba2e2fa9c27687bbc3b56ce98c840a66458d64a5/boot.sh#L110), [wger](https://github.com/wger-project/wger/blob/0e1df97834d1cd933d7aeaf7bbd75b63780c233d/extras/docker/production/entrypoint.sh#L92) |
| uWSGI, WSGI (6) | [AWX](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/tools/ansible/roles/dockerfile/templates/supervisor_web.conf.j2#L29), [GeoNode](https://github.com/GeoNode/geonode/blob/34460a35b654e0c369e9e76cfe6ebf1fc66b9bcc/docker-compose.yml#L41), [KoboToolbox](https://github.com/kobotoolbox/kpi/blob/329ae4540e4bfb14980a36b2dc3326f4e64f4788/docker/entrypoint.sh#L98), [linkding](https://github.com/sissbruecker/linkding/blob/33a9c58f57225a81d820ebd47bae653264fcbc59/bootstrap.sh#L39), [OpenStax](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/requirements/production.txt#L2)*, [Zulip](https://github.com/zulip/zulip/blob/fb820785a965b67c4ba0fcc6a4632253eb3af7b3/puppet/zulip/templates/uwsgi.ini.template.erb#L22) |
| Granian, WSGI (2) | [Sentry](https://github.com/getsentry/sentry/blob/1b18a43e6faad41ab2225c2570d27cf46e082fc4/src/sentry/services/http.py#L53), [Weblate](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/weblate/examples/granian.service#L11-L21) |
| Granian, ASGI (1) | [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx/blob/37537671a24f47a4aba01801cea4b786d9a6337d/docker/rootfs/etc/s6-overlay/s6-rc.d/svc-webserver/run#L19) |
| Uvicorn, ASGI (3) | [CVAT](https://github.com/cvat-ai/cvat/blob/598eb424c4638e27df158ab4099b51449865c169/supervisord/server.conf#L7-L10), [Docs](https://github.com/suitenumerique/docs/blob/2f11e887679c330d09a327f9655ec64197459b01/Dockerfile#L189-L195), [Saleor](https://github.com/saleor/saleor/blob/30e96205b5ec2045a8f298aea62f831a296eecfe/Dockerfile#L67) |
| Gunicorn with Uvicorn's worker, ASGI (1) | [Plane](https://github.com/makeplane/plane/blob/995d3e6ff89cfe9cf32e186e315a72d81544f040/apps/api/bin/docker-entrypoint-api.sh#L38) |

\* The repository lists the server as a requirement but doesn't include the production start command. wger's script uses Gunicorn only when `WGER_USE_GUNICORN` is `True`.

Some of these are worth a closer look:

- **You can add real-time features and keep WSGI.** [AWX](https://builtwithdjango.com/projects/awx) runs its pages on uWSGI and [starts Daphne next to it](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/tools/ansible/roles/dockerfile/templates/supervisor_web.conf.j2#L46) for WebSockets. [Zulip](https://builtwithdjango.com/projects/zulip) does the same with [a separate Tornado process](https://github.com/zulip/zulip/blob/fb820785a965b67c4ba0fcc6a4632253eb3af7b3/puppet/zulip/templates/supervisor/zulip.conf.template.erb#L46).
- **Weblate plans to move to ASGI.** [Weblate](https://builtwithdjango.com/projects/weblate) still uses WSGI by default, but its docs say [a future release will run ASGI only](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/docs/admin/install/docker.rst?plain=1#L3006-L3009).
- **ASGI doesn't mean async views.** [Plane](https://builtwithdjango.com/projects/plane) runs on ASGI, and we found no `async def` in its Python code.

We'd skip uWSGI for a new project. Its own README says it's [in maintenance mode](https://github.com/unbit/uwsgi#readme). We didn't test Granian.

## Commands to start with

**Most sites:**

```bash
gunicorn config.wsgi --workers 3 --threads 4
```

Replace `config` with the folder that contains your `wsgi.py`. Gunicorn suggests [twice your CPU cores plus one](https://gunicorn.org/design/#how-many-workers) as a first guess for workers. Each worker holds its own copy of your site in memory, so a small server may need fewer.

**Streaming, WebSockets or async views:**

```bash
uvicorn config.asgi:application --workers 2
# or, if you'd rather keep Gunicorn
gunicorn config.asgi:application -k asgi --workers 2
```

Both gave the same results in our concurrency, streaming and database tests. For WebSockets you also need [Django Channels](https://channels.readthedocs.io/en/stable/), because Django doesn't handle them itself. Install `uvicorn[standard]` in that case, since plain `uvicorn` comes without WebSocket support. We didn't test WebSockets.

Many older guides use `-k uvicorn.workers.UvicornWorker`. That still loads in Uvicorn 0.58, but it's [deprecated](https://uvicorn.dev/deployment/#gunicorn). Use the `asgi` worker above, or install `uvicorn-worker` and use `-k uvicorn_worker.UvicornWorker`.

If you start Uvicorn without `--workers`, there's one process and nothing to restart it after a crash. With `--workers 2`, we killed one and Uvicorn replaced it. Gunicorn does that even with one worker.

Both servers only accept connections from the same machine by default. In a container, add `--bind 0.0.0.0:8000` for Gunicorn or `--host 0.0.0.0` for Uvicorn.

Neither server serves your CSS and images the way `runserver` does, so [set up static files](https://docs.djangoproject.com/en/6.1/howto/static-files/deployment/) too.

## Is Uvicorn faster?

We didn't measure raw speed, because in most Django views the database and your own code take far longer than the server does. Our tests show something else: how many requests can wait at the same time. If yours are quick, you may not notice a difference.

Django's docs [give the same advice](https://docs.djangoproject.com/en/6.1/topics/async/#performance): "In general you will only want to enable ASGI mode if you have asynchronous code in your project." Start with Gunicorn and threads. When you build the first page that has to stay open, move to ASGI, and set the connection pool on the same day.

*Tested on January 1, 2027 with Gunicorn 27.0.1, Uvicorn 0.58.0, Python 3.13 and PostgreSQL 17 on Linux. Each test ran on both Django versions. We read the 24 projects' code but didn't run them.*
