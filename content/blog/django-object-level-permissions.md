---
id: 161
created: '2026-12-11T12:00:00+00:00'
modified: '2026-12-27T09:00:00+00:00'
title: 'Django Object-Level Permissions: has_perm, Guardian or Rules'
slug: django-object-level-permissions
status: PB
description: "Django's has_perm() can't decide whether a user may edit one row. Tested on Django 6.1: when to scope querysets, use django-rules or django-guardian."
level: INTERMEDIATE
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 10
  name: Authentication
  slug: authentication
author: 1
---
Alice is in an **Editors** group with Django's `notes.change_note` permission. She opens the edit page for note 2, which belongs to Carol. The view is protected by Django's `PermissionRequiredMixin`, and it returns `200`. Django is doing exactly what it was told. The permission says Alice may change notes. It never said *which* notes.

Django's built-in permissions apply to a model, not to a row. The default `ModelBackend` returns `False` whenever you pass an object to `has_perm()`, even for a user who holds the model permission. To decide whether a user may touch one record, either **filter the queryset by ownership or membership**, or add an object-aware backend: **django-rules** when the answer follows from data you already store, **django-guardian** when people grant access to individual rows.

Below are the results from a small lab on Django 6.1.4, with the code that produced them, and how four open-source Django projects from our catalog solve the same problem.

## What has_perm() answers by default

Authentication establishes who the user is. Authorization decides what they may do. If you followed the [Django user authentication guide](/blog/user-authentication), you have the first part. Django's auth app adds a permission framework for the second: each model gets `add`, `change`, `delete` and `view` permissions, which you grant to users or groups.

The lab uses one model:

```python
from django.conf import settings
from django.db import models


class Note(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
```

Alice belongs to an `editors` group holding `notes.change_note`. With only `ModelBackend` configured, these are the actual results:

| Check | Result |
|---|---|
| `alice.has_perm("notes.change_note")` | `True` |
| `alice.has_perm("notes.change_note", alice_note)` | `False` |
| `alice.has_perm("notes.change_note", carol_note)` | `False` |
| Active superuser, `has_perm(..., carol_note)` | `True` |
| Alice after `is_active = False`, `has_perm(...)` | `False` |

The `False` for Alice's *own* note surprises people, but it is documented. Django's permission framework "has a foundation for object permissions, though there is no implementation for it in the core", so [object checks always return `False` or an empty list](https://docs.djangoproject.com/en/6.1/topics/auth/customizing/#handling-object-permissions). The [`ModelBackend` reference](https://docs.djangoproject.com/en/6.1/ref/contrib/auth/#django.contrib.auth.backends.ModelBackend) adds that it returns an empty set of permissions when `obj` is not `None`. [`User.has_perm()`](https://docs.djangoproject.com/en/6.1/ref/contrib/auth/#django.contrib.auth.models.User.has_perm) returns `True` for active superusers before asking any backend. Rejecting inactive users is left to each backend; `ModelBackend` does it, which is why the deactivated Alice got `False`. Keep that in mind when you add another backend below.

So a model permission is a statement like "Alice may edit notes in general." That is the right tool for roles such as "staff can manage the product catalog." It cannot express "only her notes" on its own.

## The view that lets Alice edit Carol's note

Here is the protected view from the opening:

```python
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic import DetailView

from .models import Note


class NoteEditModelPerm(PermissionRequiredMixin, DetailView):
    model = Note
    permission_required = "notes.change_note"
```

Django's test client produced:

| Request | Response |
|---|---|
| Anonymous user, Carol's note | `302` to `/login/?next=/model-perm/2/` |
| Dave (no permission), Carol's note | `403` |
| Alice (editor), Carol's note | `200` |

The mixin's `has_permission()` calls `request.user.has_perms(perms)` without an object, so it never sees the note. Its handling of failures is also worth knowing: anonymous users are redirected to the login page, while authenticated users without the permission get `PermissionDenied` (a `403`). The `raise_exception` attribute of [`AccessMixin`](https://docs.djangoproject.com/en/6.1/topics/auth/default/#redirecting-unauthorized-requests-in-class-based-views) changes the anonymous case to a `403` as well.

## Fix 1: scope the queryset

When ownership already lives in your data, the smallest fix is to stop the view from finding other people's rows:

```python
class NoteEditOwnerScoped(PermissionRequiredMixin, DetailView):
    model = Note
    permission_required = "notes.change_note"

    def get_queryset(self):
        return Note.objects.filter(owner=self.request.user)
```

Alice now gets `200` for her note and `404` for Carol's. The model permission still decides whether she may edit notes at all; the queryset decides which notes exist for her.

The `404` is a deliberate choice: a stranger can't tell whether note 2 exists. Use it where existence is sensitive. If someone may *see* a record but not change it, return a `403` for the write instead. Apply the same queryset to list views, search, exports and API endpoints. A detail check does nothing for a list that still returns `Note.objects.all()`.

Queryset scoping needs no extra package. It becomes awkward when the rule is more than one filter, or when templates and other code need to ask "may this user edit this note?" without repeating the filter.

## Fix 2: express the rule with django-rules

[django-rules](https://github.com/dfunckt/django-rules) adds an authentication backend that evaluates Python predicates. Its README describes it as providing object-level permissions "without requiring a database": no table of grants, just a function of the user and the object.

```python
# notes/rules.py
import rules


@rules.predicate
def is_note_owner(user, note):
    return note is not None and note.owner_id == user.id


rules.add_perm("notes.change_note", rules.is_active & is_note_owner)
```

The `rules.is_active` part matters. Django's docs tell backend authors to [check `is_active` in their own permission methods](https://docs.djangoproject.com/en/6.1/topics/auth/customizing/#authorization-for-inactive-users), and the django-rules 3.5 backend passes the user straight to your predicate. In the lab, a deactivated Carol still passed `is_note_owner` alone for her own note (`True`). With `rules.is_active &` in front, the same check returned `False`.

The module has to be imported before the first check. With `rules.apps.AutodiscoverRulesConfig` in `INSTALLED_APPS`, django-rules imports each app's `rules.py` at startup. Then add its backend:

```python
# settings.py
AUTHENTICATION_BACKENDS = [
    "rules.permissions.ObjectPermissionBackend",
    "django.contrib.auth.backends.ModelBackend",
]
```

The results changed in a useful but subtle way:

| Check | Result |
|---|---|
| Alice, no object | `True` (from `ModelBackend`) |
| Alice, her own note | `True` (from the rule) |
| Alice, Carol's note | `False` |
| Carol (no model permission), no object | `False` |
| Carol, her own note | `True` |

Django grants a permission if **any** backend grants it. Alice's group permission still answers the no-object question, while the object question is decided by the rule because `ModelBackend` says `False` for objects. Carol needs no group at all to edit her own note.

Django's built-in mixin still won't pass the object, so use the rules version, which calls `get_permission_object()` and then `has_perms(perms, obj)`:

```python
from rules.contrib.views import PermissionRequiredMixin


class NoteEditRules(PermissionRequiredMixin, DetailView):
    model = Note
    permission_required = "notes.change_note"
```

Alice got `200` for her note and `403` for Carol's; Carol got `200` for her own. Because the rule runs on the object, also scope list querysets with the equivalent filter, such as `Note.objects.filter(owner=request.user)`. django-rules answers "may she edit this note?", not "which notes may she see?"

## Fix 3: store per-row grants with django-guardian

Some access is not derivable from your data: "share this document with Dave." [django-guardian](https://django-guardian.readthedocs.io/en/stable/) stores those grants in tables and adds its own backend:

```python
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "guardian.backends.ObjectPermissionBackend",
]
```

```python
from guardian.shortcuts import assign_perm, get_objects_for_user

assign_perm("notes.change_note", dave, carol_note)
```

| Check | Result |
|---|---|
| `dave.has_perm("notes.change_note")` | `False` |
| `dave.has_perm("notes.change_note", carol_note)` | `True` |
| `dave.has_perm("notes.change_note", alice_note)` | `False` |
| `get_objects_for_user(dave, "notes.change_note")` | Carol's note only |
| `get_objects_for_user(alice, "notes.change_note")` | **Both notes** |
| Same for Alice with `accept_global_perms=False` | No notes |

That fifth row is the trap. `get_objects_for_user()` defaults to `accept_global_perms=True`, so a user with the model-wide permission (Alice, via her group) gets every row. That is what you want when the global permission means "editor of everything." If group permissions mean something else in your app, pass `accept_global_perms=False` or keep global and per-row grants on different permission names.

Guardian adds tables and migrations. Grants point at rows through a generic key, so they need cleanup when objects are deleted, and revoking someone's access means removing their grants (Guardian already denies deactivated users). In return you get an audit-friendly answer to "who was given access to this?"

## The permission cache gotcha

`ModelBackend` caches permissions on the user object after the first check. In the lab, Dave got `False`, was added to the editors group, and *the same object* still returned `False`. Fetching him again from the database returned `True`. Django [documents this cache](https://docs.djangoproject.com/en/6.1/topics/auth/default/#permission-caching) and suggests re-fetching the user. It mostly affects tests and code that grants and checks in one request.

## How real Django projects handle authorization

Four open-source projects in the Built with Django catalog show each approach. We read their default branches on December 11, 2026; links point to those commits.

| Project | Approach | Evidence |
|---|---|---|
| [Baby Buddy](/projects/baby-buddy) | Built-in model permissions | `ModelBackend` after django-axes' lockout backend in [settings](https://github.com/babybuddy/babybuddy/blob/59742df47f4083784186aeffc4d7d615323cbbaf/babybuddy/settings/base.py#L156-L159); core create, update and delete views use a [`PermissionRequiredMixin` subclass](https://github.com/babybuddy/babybuddy/blob/59742df47f4083784186aeffc4d7d615323cbbaf/babybuddy/mixins.py#L16-L18). One owner check: a timer can be [consumed by its owner or a user with `core.delete_timer`](https://github.com/babybuddy/babybuddy/blob/59742df47f4083784186aeffc4d7d615323cbbaf/core/models.py#L707-L712) |
| [Healthchecks](/projects/healthchecks) | Membership checks, no Django permissions | [`_get_project_for_user()`](https://github.com/healthchecks/healthchecks/blob/486b7b1911277690937a81568a7751dead47e1d2/hc/front/views.py#L172-L194) allows superusers and the owner and returns `404` without a `Member` row; `_get_rw_project_for_user()` raises `PermissionDenied` for read-only members on write actions |
| [Paperless-ngx](/projects/paperless-ngx) | django-guardian plus an owner check | [Guardian's backend before `ModelBackend`](https://github.com/paperless-ngx/paperless-ngx/blob/1fe50b4b6f1755fc4ddf7de5941e5ff97ecfbdd1/src/paperless/settings/__init__.py#L313-L317); its [API permission class](https://github.com/paperless-ngx/paperless-ngx/blob/1fe50b4b6f1755fc4ddf7de5941e5ff97ecfbdd1/src/documents/permissions.py#L78-L101), a Django REST Framework object-permission class (DRF's own permission layer is outside this lab), allows the owner, checks object permissions for others, and allows objects with no owner |
| [NetBox](/projects/netbox) | Custom permission model and backend | An [`ObjectPermission` model](https://github.com/netbox-community/netbox/blob/3d944b8d686b376ceb428cd4c6ff64820d0f9341/netbox/users/models/permissions.py#L17-L48) with actions and JSON constraints; the [backend's `has_perm()`](https://github.com/netbox-community/netbox/blob/3d944b8d686b376ceb428cd4c6ff64820d0f9341/netbox/netbox/authentication/__init__.py#L115-L166) turns constraints into a queryset filter and checks the row exists ([docs](https://netboxlabs.com/docs/netbox/administration/permissions/)) |

The pattern follows the product. Baby Buddy's `Child` model has no owner field, so every account on an instance works with the same children's records and "who may edit feedings" is a role question. Healthchecks has teams, so access follows project membership. Paperless-ngx shares individual documents, so it stores grants. NetBox administrators write policies such as "change active sites in the Americas region," which its documentation expresses as a JSON query filter rather than one grant per row.

Paperless-ngx's last branch is a product decision to copy deliberately: a document with no owner is allowed for anyone who passes the model-level check. If you're choosing a document system to run rather than reading one, our [comparison of Django document management systems](https://builtwithdjango.com/blog/django-document-management-systems) puts Paperless-ngx next to Mayan EDMS.

## Which one should you use?

1. **Everyone in a role may act on every row** (back-office staff, a single household): built-in model permissions and groups.
2. **Access follows a field you already have** (owner, team, organization membership): scope querysets. Add django-rules when the same rule must also answer templates, admin or API checks without duplication.
3. **People share individual objects with specific users or groups**: django-guardian, with a plan for revoking grants and for what global permissions mean.
4. **Administrators define conditional policies across many models**: you are building a policy system. Study NetBox's design before writing your own.

Whatever you choose, test the denials, not just the happy path. The lab's eight tests check another user's note, a missing permission, an anonymous request, a deactivated owner and the stale cache. A passing test where Alice edits her own note proves nothing about Carol's. Logging failed attempts is a separate decision: Djass's [Django audit log guide](https://djass.dev/blog/django-audit-log) points out that a rejected permission change can leave no model history and needs its own audit event.

## Lab details

The results above came from Django's test runner on Python 3.12.8, Django 6.1.4, django-guardian 3.5.3 and rules 3.5, with in-memory SQLite. All eight tests passed. Each scenario ran with only its own `AUTHENTICATION_BACKENDS` setting. The lab did not test Django REST Framework permission classes, the admin, async `ahas_perm()`, PostgreSQL or performance with many grants.

If you use Django REST Framework, first check that every view requires a login: we published [a test that lists the open ones](https://builtwithdjango.com/blog/django-api-frameworks#a-test-that-finds-open-views).
