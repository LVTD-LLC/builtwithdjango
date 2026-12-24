---
id: 165
created: '2026-12-24T09:00:00+00:00'
modified: '2026-12-24T09:00:00+00:00'
title: 'Django Tailwind CSS Setup: Tailwind 4 Without Node.js'
slug: django-tailwind-css-setup
status: PB
description: "Add Tailwind CSS 4 to a Django project without Node.js. Tested on Django 5.2 and 6.1: setup, missing classes, collectstatic errors and package choice."
level: BEGINNER
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 11
  name: Frontend
  slug: frontend
- id: 13
  name: TailwindCSS
  slug: tailwindcss
author: 1
---
You can add Tailwind CSS 4 to Django with one Python package and no Node.js. Tailwind publishes a standalone command-line program, and [django-tailwind-cli](https://github.com/django-commons/django-tailwind-cli) downloads it, runs it and gives you a template tag for the result.

The setup takes a few minutes. The problems come later: a class that works in one template and not in another, or a `collectstatic` that fails on the day you deploy. This guide covers both.

We ran every step in fresh projects on **Django 5.2.20 and Django 6.1.4** with Python 3.13, Tailwind CSS 4.3.5 and django-tailwind-cli 4.13.0, on Linux.

## Install Tailwind CSS in a Django project

Install the package:

```bash
python -m pip install django-tailwind-cli
```

Add this to `settings.py`. If you already have `STATICFILES_DIRS`, keep your entries and don't add `assets`. The package writes its CSS into the first entry, so replace `assets` with that directory in the rest of this guide.

```python
INSTALLED_APPS += ["django_tailwind_cli"]

STATICFILES_DIRS = [BASE_DIR / "assets"]
STATIC_ROOT = BASE_DIR / "staticfiles"

TAILWIND_CLI_VERSION = "4.3.5"
TAILWIND_CLI_SRC_CSS = "styles/main.css"
```

The last two settings are optional, but set them now:

- **`TAILWIND_CLI_VERSION`** defaults to `"latest"`, so two builds of the same commit can use different Tailwind versions. Pin it.
- **`TAILWIND_CLI_SRC_CSS`** points to a stylesheet you own. Without it, the package manages its own file in `.django_tailwind_cli/`. When we edited that file, the next build put the original back and kept our version as `source.css.bak`.

Create `styles/main.css` next to `manage.py`:

```css
@import "tailwindcss";

@theme {
  --color-brand: #0f766e;
}
```

Tailwind 4 is configured in CSS, so there is no `tailwind.config.js`. The `@theme` block above gives you classes such as `bg-brand` and `text-brand`.

Create the output directory, then load the stylesheet in your base template:

```bash
mkdir -p assets
```

```html
{% load tailwind_cli %}
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>My Django site</title>
    {% tailwind_css %}
  </head>
  <body>{% block content %}{% endblock %}</body>
</html>
```

Start Django and the Tailwind watcher together:

```bash
python manage.py tailwind runserver
```

The first run downloads the Tailwind program, about 109 MB on Linux. After that, saving a template rebuilds the CSS. Refresh the page to see it.

Add two lines to `.gitignore`, because both paths are generated:

```
.django_tailwind_cli/
assets/css/tailwind.css
```

## Why a Tailwind class is missing

Tailwind reads your files as plain text and looks for class names. It doesn't run your templates. That explains the three cases below.

### The class name is built from a variable

```html
<p class="bg-{{ tone }}-600">Saved</p>
```

With `tone` set to `rose`, Django renders `bg-rose-600`, but that text never appears in a file, so our build had no such class. Write the full names instead:

```html
<p class="{% if saved %}bg-emerald-600{% else %}bg-rose-600{% endif %}">Saved</p>
```

### The class comes from an installed package

Classes in your own Python files work. A form widget with `attrs={"class": "rounded-lg border-fuchsia-300"}` in `forms.py` was picked up without any configuration.

Templates inside an installed package are different, because Tailwind skips your `.venv`. We installed [crispy-tailwind](https://github.com/django-crispy-forms/crispy-tailwind), whose templates use `bg-red-100` for error messages. The class was missing until we added the package to `styles/main.css`:

```css
@source "../.venv/lib/python3.13/site-packages/crispy_tailwind";
```

Include the whole package, not only its templates. crispy-tailwind also keeps class names in Python files, including the blue of its submit button.

The path is relative to the CSS file. It also contains your Python version, and it will be different in a Docker image that installs packages globally. Check it wherever you build, not just on your laptop.

### The file is in .gitignore

Tailwind [skips files listed in `.gitignore`](https://tailwindcss.com/docs/detecting-classes-in-source-files). If you generate templates into an ignored directory, add that directory with `@source` too.

The reverse can happen as well. Tailwind skips `.venv/` and `venv/` by name, but not `env/`. New virtual environments often contain their own `.gitignore`, which hides them. When we tested an `env/` without that file, in a project with no `.gitignore`, Tailwind scanned all of it. The build went from under 0.1 seconds to about 1 second, and the CSS grew from 5 KB to 16 KB of mostly unused classes. If your output is suddenly bigger, look for a directory that should be ignored.

## Build Tailwind before collectstatic

In production, build the CSS and then collect it:

```bash
python manage.py tailwind build
python manage.py collectstatic --noinput
```

The order matters if you use hashed filenames, through Django's `ManifestStaticFilesStorage` or WhiteNoise's `CompressedManifestStaticFilesStorage`. In the wrong order, `collectstatic` still succeeds. The error arrives with the first page view:

```
ValueError: Missing staticfiles manifest entry for 'css/tailwind.css'
```

In the right order, the template tag linked to a hashed file such as `/static/css/tailwind.f038e6dfb6f9.css`.

If you haven't chosen how to serve static files yet, this [tested WhiteNoise setup](https://djass.dev/blog/django-whitenoise) is a good start (Djass is made by the same company as Built with Django).

You only need the Tailwind program while building. We deleted `.django_tailwind_cli/` after `collectstatic` and the page still rendered with its stylesheet link, so a multi-stage Docker build can leave the program behind.

### "The file 'src/tailwindcss' could not be found"

This error appears when your **source** CSS is inside a static directory, for example `assets/src/input.css`:

```
The file 'src/tailwindcss' could not be found with
<django.contrib.staticfiles.storage.ManifestStaticFilesStorage object ...>
```

Django collects the source file, sees `@import "tailwindcss"` and looks for a static file with that name. WhiteNoise's storage reports the same problem in different words: "The CSS file 'src/input.css' references a file which could not be found".

Move the source outside every static directory. That is why this guide uses `styles/main.css` and not `assets/`. `python manage.py check` reports `django_tailwind_cli.W001` if the file is inside a `STATICFILES_DIRS` directory. It doesn't warn about an app's own `static/` folder, where `collectstatic` fails in the same way.

## django-tailwind-cli, django-tailwind or the plain CLI?

The names are easy to confuse. These are separate projects, and all three options worked on both Django versions.

| Option | Choose it when | What it adds |
|---|---|---|
| [django-tailwind-cli](https://github.com/django-commons/django-tailwind-cli) 4.13.0 | You want the smallest setup and no Node.js | One app, a few settings, daisyUI support |
| [django-tailwind](https://github.com/timonweb/django-tailwind) 4.6.0 | You need npm plugins or your own PostCSS steps | A `theme` app in your project; standalone or npm mode |
| [Tailwind's CLI](https://tailwindcss.com/docs/installation/tailwind-cli) directly | You already have a build script | Nothing in Django; you manage the download and the watcher |

django-tailwind also has a mode without Node.js. Its [comparison page](https://django-tailwind.readthedocs.io/en/latest/standalone-vs-npm.html) says that mode supports daisyUI but no other plugins. When we generated a project with it, it downloaded Tailwind 4.3.3, not the newest 4.3.5, so check the version if you need a recent feature.

If your project already bundles JavaScript, let that tool build the CSS too. Our [Webpack and Tailwind guide](/blog/set-up-webpack-and-tailwind) covers that route with Tailwind 3. Don't mix its configuration with this one: Tailwind 4 uses different directives and a different PostCSS plugin.

## Check it before you deploy

1. Run `python manage.py tailwind build` and search `assets/css/tailwind.css` for a class you use, such as `bg-brand`.
2. Run `collectstatic` with your production settings, not only your local ones. The manifest errors above don't appear with Django's default storage.
3. Open a page with `DEBUG = False`, using the static file server you use in production, and confirm that the stylesheet request returns 200. Django's `runserver` doesn't serve static files when `DEBUG` is `False`, so a 404 there doesn't mean that the build failed.

Next, use the same classes on your login and signup pages with the [django-allauth styling guide](/blog/styling-authentication-pages). If the Django admin is what you want to restyle, [Unfold](/blog/django-unfold-admin-setup) already ships a Tailwind-based admin theme.
