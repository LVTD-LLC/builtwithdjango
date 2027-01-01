---
id: 162
created: '2026-12-18T09:00:00+00:00'
modified: '2027-01-01T09:30:00+00:00'
title: 'Django Unfold Admin Setup: Install It Without the Empty Admin'
slug: django-unfold-admin-setup
status: PB
description: "Set up django-unfold on an existing Django admin. Tested on Django 5.2 and 6.1: app order, Python 3.13, User and Group forms, and inlines."
level: INTERMEDIATE
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
You install [Unfold](https://builtwithdjango.com/projects/unfold-admin), add `"unfold"` to `INSTALLED_APPS`, reload `/admin/` and... every model is gone. The index has no apps, and every change page returns 404. `manage.py check` says "no issues".

Nothing is broken in your models. **`"unfold"` is listed after `django.contrib.admin`.** Move it above, and the admin comes back. Once it renders, you still need to change three more things on an existing project before every page actually looks like Unfold.

We tested each step below in a fresh project on **Django 5.2.20 and Django 6.1.4 with django-unfold 0.112.0** (Python 3.13), by loading the admin pages with Django's test client and checking which stylesheet and form classes they rendered.

## Check your Python version first

Since **django-unfold 0.111.0** (November 2026), the package requires **Python 3.13 or newer**. Versions 0.110.x still support Python 3.12.

pip doesn't fail on Python 3.12. It quietly installs the newest version that supports your interpreter. On Python 3.12, `pip install django-unfold` gave us **0.110.1**, not 0.112.0. That's fine if you know about it, but anything from the current docs that arrived in 0.111 or later won't exist. Check what you actually got:

```bash
python --version
pip show django-unfold
```

If you deploy with a different Python than you develop with, pin the version in your requirements so both environments get the same Unfold.

## Put unfold before django.contrib.admin

```python
INSTALLED_APPS = [
    "unfold",  # must come before django.contrib.admin
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # your apps
]
```

The order matters for two reasons, and only one of them is about templates.

When Unfold's app loads, it replaces `django.contrib.admin.site` with its own `UnfoldAdminSite`. Django's admin app scans every `admin.py` file in its own `ready()` step. If `unfold` comes **first**, the swap happens before that scan, so your models register on Unfold's site. If `unfold` comes **after** `django.contrib.admin`, the scan has already registered everything on Django's site, and then Unfold swaps in a fresh, empty one. That's the site your `admin.site.urls` serves.

In our test with `unfold` second, the admin index rendered Django's stock admin with **no models at all, not even Users and Groups**, and the Order, User and Group change pages all returned **404**. `python manage.py check` reported no issues in both Django versions. If your admin suddenly looks empty after installing Unfold, check the app order before you debug your `admin.py`.

## Inherit from Unfold's ModelAdmin and inlines

With the order fixed, the admin uses Unfold's layout, sidebar and stylesheet. But any admin class that still inherits from `django.contrib.admin.ModelAdmin` renders its form fields with Django's default widgets. In our test, the `customer` field on a plain `ModelAdmin` was rendered with Django's `vTextField` class, not Unfold's input styling. You get a Tailwind shell with stock Django inputs inside it.

Switch the base classes, including inlines:

```python
from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import Order, OrderLine


class OrderLineInline(TabularInline):
    model = OrderLine


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    inlines = [OrderLineInline]
```

`unfold.admin` also has `StackedInline` if you use stacked inlines. Do it one model at a time. Each converted admin is a normal `ModelAdmin` subclass, so existing options like `list_display`, `search_fields` and `readonly_fields` carry over. If one of those columns returns a link or a badge, build it with [`format_html()`](https://builtwithdjango.com/blog/django-format-html); calls without arguments raise an error on Django 6.

## Re-register User and Group

The admins you didn't write are the easiest to miss. Django registers `User` and `Group` with its own `UserAdmin` and `GroupAdmin`, which inherit from Django's `ModelAdmin`. With only the steps above, our User change and add pages still used Django's `vTextField` inputs.

Unregister them and register them again with Unfold as a second base class and Unfold's auth forms:

```python
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass
```

Put this in any app's `admin.py`. Because `unfold` loaded first, `admin.site` here is already Unfold's site, so `unregister()` finds the built-in registrations. With this in place, the User change, add and password pages all rendered with Unfold's input classes on both Django versions.

If you use a [custom user model](https://builtwithdjango.com/blog/user-authentication), register your model instead of `User`. Unfold's `UserCreationForm` and `UserChangeForm` subclass Django's forms of the same name, whose `Meta.model` is the built-in `User`. For a custom model, subclass them and set `Meta.model`, exactly as you would with Django's own forms.

## Check third-party admin classes

The same rule applies to admin classes that ship with packages. Anything that subclasses Django's `ModelAdmin` will look like the plain admin above. Unfold includes adapters for several common packages under `unfold.contrib`, including django-import-export, django-guardian, django-simple-history, django-reversion and django-constance. The [Unfold README](https://github.com/unfoldadmin/django-unfold#readme) lists the integrations and links to a guide for each. Add only the ones you use, following each guide.

## A quick checklist

1. `python --version` is 3.13 or newer, or you've pinned an Unfold version that supports your Python.
2. `"unfold"` is above `"django.contrib.admin"` in `INSTALLED_APPS`.
3. Your model admins and inlines inherit from `unfold.admin`.
4. `User` and `Group` (or your custom user model) are re-registered with Unfold.
5. Third-party admins use their `unfold.contrib` integration, or you've accepted that they keep Django's styling.

If you're still deciding between extending Django admin and building a separate internal dashboard, [see how other Django projects](https://builtwithdjango.com/projects/) handle their back office.
