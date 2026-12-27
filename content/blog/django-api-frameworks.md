---
id: 167
created: '2026-12-27T09:00:00+00:00'
modified: '2026-12-27T09:00:00+00:00'
title: 'Django API Frameworks: What 24 Open-Source Projects Use'
slug: django-api-frameworks
status: PB
description: "We read the source of 24 Django projects: 21 use Django REST Framework and none use Django Ninja. See who can call their APIs by default, and test your own."
level: INTERMEDIATE
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
Django REST Framework (DRF) is still what most well-known open-source Django projects use to build an API. We read the source code of 24 of them:

- **21 use Django REST Framework.**
- **None use Django Ninja.**
- **1 uses GraphQL only** (Saleor). NetBox offers GraphQL next to its DRF API.
- **2 use no API framework** (Zulip and Healthchecks).

We also checked what happens when a developer adds a view and forgets to say who can use it. In 9 of the 21 DRF projects, the project-wide default lets anyone call it. That's how DRF works until you change a setting, and Django's own login middleware doesn't protect you. Below is [a test that finds these views](#a-test-that-finds-open-views) in your project.

## What each project uses

These are the 24 projects in our list of [websites and apps built with Django](https://builtwithdjango.com/projects/#django-website-examples). We picked them because they're well known and their code is public, so this isn't a survey of all Django sites. The links open the lines we read, at the commits we pinned on December 22, 2026.

| Project | API built with |
|---|---|
| [Plane](https://builtwithdjango.com/projects/plane) | [DRF](https://github.com/makeplane/plane/blob/995d3e6ff89cfe9cf32e186e315a72d81544f040/apps/api/pyproject.toml#L10) |
| [CVAT](https://builtwithdjango.com/projects/cvat) | [DRF](https://github.com/cvat-ai/cvat/blob/598eb424c4638e27df158ab4099b51449865c169/cvat/requirements/base.txt#L101) |
| [InvenTree](https://builtwithdjango.com/projects/inventree) | [DRF](https://github.com/inventree/InvenTree/blob/ea8b54d468c98e6a775d5612c10ce648a20ec96c/src/backend/requirements.txt#L767) |
| [linkding](https://builtwithdjango.com/projects/linkding) | [DRF](https://github.com/sissbruecker/linkding/blob/33a9c58f57225a81d820ebd47bae653264fcbc59/pyproject.toml#L12) |
| [Tandoor](https://builtwithdjango.com/projects/tandoor-dev) | [DRF](https://github.com/TandoorRecipes/recipes/blob/ba2e2fa9c27687bbc3b56ce98c840a66458d64a5/requirements.txt#L5) |
| [AWX](https://builtwithdjango.com/projects/awx) | [DRF](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/requirements/requirements.txt#L162) |
| [pretix](https://builtwithdjango.com/projects/pretix) | [DRF](https://github.com/pretix/pretix/blob/b73cea601ad6fdefaea0c42937e35ca5ba82f7f7/pyproject.toml#L60) |
| [NetBox](https://builtwithdjango.com/projects/netbox) | [DRF](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/requirements.txt#L17), plus [GraphQL with Strawberry](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/requirements.txt#L40-L41) |
| [Sentry](https://builtwithdjango.com/projects/sentry) | [DRF](https://github.com/getsentry/sentry/blob/1b18a43e6faad41ab2225c2570d27cf46e082fc4/pyproject.toml#L35) |
| [Weblate](https://builtwithdjango.com/projects/weblate) | [DRF](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/pyproject.toml#L156) |
| [pretalx](https://builtwithdjango.com/projects/pretalx) | [DRF](https://github.com/pretalx/pretalx/blob/4df507af0960c244b99fcb388c20e799cf01e7bb/pyproject.toml#L51) |
| [wger](https://builtwithdjango.com/projects/wger) | [DRF](https://github.com/wger-project/wger/blob/0e1df97834d1cd933d7aeaf7bbd75b63780c233d/pyproject.toml#L48) |
| [Docs](https://builtwithdjango.com/projects/docs) | [DRF](https://github.com/suitenumerique/docs/blob/2f11e887679c330d09a327f9655ec64197459b01/src/backend/pyproject.toml#L45) |
| [GeoNode](https://builtwithdjango.com/projects/geonode) | [DRF](https://github.com/GeoNode/geonode/blob/34460a35b654e0c369e9e76cfe6ebf1fc66b9bcc/pyproject.toml#L89), plus [older Tastypie endpoints](https://github.com/GeoNode/geonode/blob/34460a35b654e0c369e9e76cfe6ebf1fc66b9bcc/pyproject.toml#L59) |
| [KoboToolbox](https://builtwithdjango.com/projects/kobotoolbox) | [DRF](https://github.com/kobotoolbox/kpi/blob/329ae4540e4bfb14980a36b2dc3326f4e64f4788/dependencies/pip/requirements.txt#L188) |
| [MediaCMS](https://builtwithdjango.com/projects/mediacms) | [DRF](https://github.com/mediacms-io/mediacms/blob/bc09f24a3bd327d0750ee31f7ca8f061a1298669/requirements.txt#L2) |
| [OpenStax](https://builtwithdjango.com/projects/openstax) | [DRF](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/requirements/base.txt#L21) |
| [Paperless-ngx](https://builtwithdjango.com/projects/paperless-ngx) | [DRF](https://github.com/paperless-ngx/paperless-ngx/blob/37537671a24f47a4aba01801cea4b786d9a6337d/pyproject.toml#L42) |
| [Pontoon](https://builtwithdjango.com/projects/pontoon) | [DRF](https://github.com/mozilla/pontoon/blob/d328b1235e904143f49bf670428c1bfa4c48232f/requirements/1-prod.txt#L463) |
| [Python.org](https://builtwithdjango.com/projects/pythonorg) | [DRF](https://github.com/python/pythondotorg/blob/0348f6b3a05cf5ebc7df7a71e6b2697696c22358/pyproject.toml#L39), plus [older Tastypie endpoints](https://github.com/python/pythondotorg/blob/0348f6b3a05cf5ebc7df7a71e6b2697696c22358/pyproject.toml#L35) |
| [Read the Docs](https://builtwithdjango.com/projects/read-the-docs) | [DRF](https://github.com/readthedocs/readthedocs.org/blob/6c6cf410a1f87794bf95b59609057a065cb6a323/requirements/pip.txt#L137) |
| [Saleor](https://builtwithdjango.com/projects/saleor) | [GraphQL with Graphene](https://github.com/saleor/saleor/blob/30e96205b5ec2045a8f298aea62f831a296eecfe/pyproject.toml#L38) |
| [Healthchecks](https://builtwithdjango.com/projects/healthchecks) | [Plain Django views](https://github.com/healthchecks/healthchecks/blob/54c16e9243a4e43a695ca24b1d547f266aa7fe17/hc/api/urls.py#L49) |
| [Zulip](https://builtwithdjango.com/projects/zulip) | [Its own dispatcher](https://github.com/zulip/zulip/blob/fb820785a965b67c4ba0fcc6a4632253eb3af7b3/zerver/lib/rest.py#L220) |

## Why nobody here uses Django Ninja

The code doesn't say, but timing is a likely reason. Django Ninja's [first release](https://pypi.org/project/django-ninja/#history) was in December 2019, and moving a working API to another framework can change its responses for every client. Python.org and GeoNode show how slow that is: both use DRF and still serve older endpoints built with Tastypie.

So don't read this as proof that Ninja is a poor choice. It means that if you want large, real codebases to learn from, DRF has many more of them. To compare how the two behave, see [the same API built with both](https://djass.dev/blog/django-ninja-vs-drf) on Djass, which has the same owner as Built with Django.

## DRF is open until you change it

If you don't set `DEFAULT_PERMISSION_CLASSES`, DRF [allows unrestricted access](https://www.django-rest-framework.org/api-guide/permissions/#setting-the-permission-policy). We made a `ModelViewSet` with no permission settings and sent it requests without logging in. It let us create a record and delete it.

Requiring a login takes one setting:

```python
# settings.py
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}
```

The same requests then got a `403`. (With token authentication listed first, you'd get a `401`.)

Twelve of the 21 DRF projects change the default. This is what a new view gets if its author doesn't set a rule:

| Project | Default access |
|---|---|
| Plane | [Login required](https://github.com/makeplane/plane/blob/995d3e6ff89cfe9cf32e186e315a72d81544f040/apps/api/plane/settings/common.py#L147) |
| CVAT | [Login required](https://github.com/cvat-ai/cvat/blob/598eb424c4638e27df158ab4099b51449865c169/cvat/settings/base.py#L186-L189) |
| InvenTree | [Login required](https://github.com/inventree/InvenTree/blob/ea8b54d468c98e6a775d5612c10ce648a20ec96c/src/backend/InvenTree/InvenTree/settings.py#L635) |
| linkding | [Login required](https://github.com/sissbruecker/linkding/blob/33a9c58f57225a81d820ebd47bae653264fcbc59/bookmarks/settings/base.py#L150) |
| Tandoor | [Login required](https://github.com/TandoorRecipes/recipes/blob/ba2e2fa9c27687bbc3b56ce98c840a66458d64a5/recipes/settings.py#L452) |
| AWX | [Login required, own class](https://github.com/ansible/awx/blob/007e21f7c044206716b88dc561dda0871a604a71/awx/settings/defaults.py#L377) |
| pretix | [Login or API token required, own class](https://github.com/pretix/pretix/blob/b73cea601ad6fdefaea0c42937e35ca5ba82f7f7/src/pretix/settings.py#L493-L495) |
| NetBox | [Login required unless you turn that off, own class](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/netbox/netbox/settings.py#L817-L819) |
| Sentry | [Nobody, until the view says who](https://github.com/getsentry/sentry/blob/1b18a43e6faad41ab2225c2570d27cf46e082fc4/src/sentry/conf/server.py#L1552) |
| Weblate | [Anyone can read, login to write](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/weblate/api/spectacular.py#L285-L290) |
| pretalx | [Own class: depends on the event and token](https://github.com/pretalx/pretalx/blob/4df507af0960c244b99fcb388c20e799cf01e7bb/src/pretalx/settings.py#L628) |
| wger | [Own class: open unless the view is marked private](https://github.com/wger-project/wger/blob/0e1df97834d1cd933d7aeaf7bbd75b63780c233d/wger/utils/permissions.py#L31-L41) |

Sentry goes further: its default is [a class that always says no](https://github.com/getsentry/sentry/blob/1b18a43e6faad41ab2225c2570d27cf46e082fc4/src/sentry/api/permissions.py#L97-L99), so a view does nothing until someone decides who may use it.

The other nine keep the open default. That isn't proof of a problem: many of their views set a stricter rule, some filter the data themselves, and some data is meant to be public. We didn't check every view, and this isn't a security review.

There are two things a login default won't do:

- **It isn't added to a view's own rules.** If a view sets `permission_classes`, that list replaces the default. A view with only your own `IsProjectOpen` class no longer checks for a login.
- **It doesn't check who owns a record.** Any logged-in user passes `IsAuthenticated`. You still need to filter the queryset or [check permissions on each object](https://builtwithdjango.com/blog/django-object-level-permissions).

## Django's login middleware skips DRF views

Django 5.1 added [`LoginRequiredMiddleware`](https://docs.djangoproject.com/en/6.1/ref/middleware/#django.contrib.auth.middleware.LoginRequiredMiddleware), which sends visitors to the login page unless a view is marked public. It's easy to assume it covers your API too. It doesn't: DRF [marks all its views as exempt](https://github.com/encode/django-rest-framework/blob/3.18.3/rest_framework/views.py#L142-L145) and tells you to use `IsAuthenticated` instead.

We turned the middleware on and called each kind of view without logging in:

| View | Without the middleware | With the middleware |
|---|---|---|
| Normal Django view | `200` | `302` to the login page |
| DRF view, no permission settings | `200` | `200` |
| DRF view, `IsAuthenticated` default | `403` | `403` |
| Ninja view, no `auth` | `200` | `302` to the login page |
| Ninja view, `auth=django_auth` | `401` | `302` to the login page |

Ninja has the opposite problem. Its views aren't exempt, so an API client with a valid key in its header was also redirected to the login page, because it had no session. Putting `@login_not_required` on the Ninja function didn't help. Exempting the URL patterns did:

```python
# urls.py
from django.contrib.auth.decorators import login_not_required
from django.urls import path

from .api import api  # your NinjaAPI object

api_urls = api.urls
for pattern in api_urls[0]:
    login_not_required(pattern.callback)

urlpatterns = [
    path("api/", api_urls),
]
```

Read `api.urls` only once, as above, because each read builds new URL patterns. Only do this if `api` has its own `auth`, because these URLs no longer get the middleware's protection.

Weblate shows the full setup for DRF. When a site requires login, it [turns on the middleware](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/weblate/settings_example.py#L458-L462) and also [switches DRF's default to `IsAuthenticated`](https://github.com/WeblateOrg/weblate/blob/4459e2cc1f324106cd25074b36414eba9f7a6383/weblate/api/spectacular.py#L285-L290).

## A test that finds open views

This test goes through your URLs and lists the DRF views it finds that don't include `IsAuthenticated` or `IsAdminUser`. It fails until you've looked at each one and added it to `REVIEWED`:

```python
from django.test import SimpleTestCase
from django.urls import URLResolver, get_resolver
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.views import APIView

NEEDS_LOGIN = {IsAuthenticated, IsAdminUser}

# Views that don't require a login. Add to this list on purpose.
REVIEWED = {
    "notes.views.health",
}


def callbacks(patterns):
    for pattern in patterns:
        if isinstance(pattern, URLResolver):
            yield from callbacks(pattern.url_patterns)
        else:
            yield pattern.callback


class ApiAccessTests(SimpleTestCase):
    def test_views_without_a_login_check_are_reviewed(self):
        found = set()
        for callback in callbacks(get_resolver().url_patterns):
            view = getattr(callback, "cls", None)
            if view is None or not issubclass(view, APIView):
                continue
            permissions = callback.initkwargs.get("permission_classes", view.permission_classes)
            decides_in_code = view.get_permissions is not APIView.get_permissions
            if decides_in_code or not NEEDS_LOGIN.intersection(permissions):
                name = f"{view.__module__}.{view.__name__}"
                actions = getattr(callback, "actions", None) or {}
                found.update([f"{name}.{action}" for action in actions.values()] or [name])
        self.assertEqual(found, REVIEWED)
```

Save it where your test runner will find it, such as `tests/test_api_access.py`, and replace the example in `REVIEWED` with your own views. The first run gives you the list to review. After that, it fails when someone adds a view without a login check, and also when a reviewed view is removed.

In our test project it caught views left on the open default, views with an empty permission list, views with only a custom class, an `@action` that overrode its viewset, and `IsAdminUser | AllowAny`. It has limits:

- **It can miss open views.** It doesn't notice a view that overrides `check_permissions()`, `initial()` or `dispatch()`, a view hidden behind a decorator that doesn't use `functools.wraps`, or URLs outside your `ROOT_URLCONF`. A pass doesn't prove that every view is closed.
- It flags every view that overrides `get_permissions()`, because it can't tell what that code will return.
- It doesn't know your own classes. If one always requires a login, add it to `NEEDS_LOGIN`.
- It only sees DRF views, so Ninja and plain Django views need their own check. With Ninja, pass `auth` to `NinjaAPI()` so that new endpoints are closed by default. That doesn't hide Ninja's docs pages; use its `docs_decorator` option for those.
- It checks for a login, not for the right user.

## Check the browsable API too

DRF's web interface for trying out an API is on by default. Its forms can show more than you expect. Docs [turned it off](https://github.com/suitenumerique/docs/blob/2f11e887679c330d09a327f9655ec64197459b01/src/backend/impress/settings.py#L442-L447), and a comment explains why: a form for a foreign key lists every possible value, so it can show users records from other parts of the database. NetBox keeps the interface but [removes the forms](https://github.com/netbox-community/netbox/blob/22c4bfbcf52827489013e459f7df6b494b00fef1/netbox/netbox/api/renderers.py#L10-L18).

To return JSON only, add this to `REST_FRAMEWORK`:

```python
"DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
```

## Most of them generate their API docs

14 of the 21 DRF projects use [drf-spectacular](https://drf-spectacular.readthedocs.io/), which writes an OpenAPI description from your views and serializers. MediaCMS uses drf-yasg, an older package for the same job. If you pick DRF today, plan to add drf-spectacular. Django Ninja generates OpenAPI without an extra package.

## Which one to pick

- **You want the most examples, packages and people who know it:** DRF. Set `DEFAULT_PERMISSION_CLASSES` before you write the first view.
- **You're starting a new API and like type hints:** Django Ninja is a reasonable choice, but you'll find fewer large projects to copy from. Set `auth` on the API object.
- **Clients need to choose their own fields across many related objects:** look at GraphQL, and at how [Saleor attaches permissions to fields](https://github.com/saleor/saleor/blob/30e96205b5ec2045a8f298aea62f831a296eecfe/saleor/graphql/core/fields.py#L43).
- **You have a handful of endpoints:** plain Django views can be enough. [Healthchecks](https://builtwithdjango.com/projects/healthchecks) runs its API on `JsonResponse`, with [two small decorators](https://github.com/healthchecks/healthchecks/blob/54c16e9243a4e43a695ca24b1d547f266aa7fe17/hc/api/decorators.py#L33-L93) that check the API key on most views.
- **You already have a working API:** keep it. None of these projects suggests that switching is worth breaking your clients.

For the other big choice these projects make, see [which task queues they use](https://builtwithdjango.com/blog/django-task-queues).

## How we checked

We searched each project's dependency files and Python imports for DRF, Django Ninja, Graphene, Strawberry, Ariadne and Tastypie, then read the `REST_FRAMEWORK` settings and any custom permission class they name. We ran the access tests on Django 5.2.20 and 6.1.4 with DRF 3.18.3, Django Ninja 1.8.0 and Python 3.13, using Django's test client. Both Django versions gave the same results. We didn't run the 24 projects themselves.
