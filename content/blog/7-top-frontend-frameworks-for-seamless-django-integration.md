---
id: 16
created: '2025-12-08 17:37:33.433413+00:00'
modified: '2026-12-18T18:00:00+00:00'
title: 'Django Frontend: How to Choose Between Templates, HTMX and React'
slug: 7-top-frontend-frameworks-for-seamless-django-integration
status: PB
description: A practical guide to Django frontend options, from templates and HTMX to React islands, Inertia
  and a separate SPA, with tested code and real open-source examples.
unsplashID: ''
icon: ''
level: BEGINNER
type: ARTICLE
tag_list:
- id: 1
  name: Django
  slug: django
- id: 26
  name: frontend frameworks django
  slug: frontend-frameworks-django
- id: 30
  name: javascript frameworks django
  slug: javascript-frameworks-django
author: 1
---
"What frontend should I use with Django?" usually gets answered with a list of JavaScript frameworks. That skips the decision that matters more: **where your HTML gets rendered.**

Pick the architecture first. The framework choice gets much easier after that.

This guide covers the five setups people actually ship, with code you can copy and open-source Django projects from the [Built with Django catalog](https://builtwithdjango.com/projects/) that use each one.

*Versions referenced: Django 6.1, htmx 2.0, Alpine.js 3, Stimulus 3, Turbo 8, React 19, Vue 3.5, Svelte 5, checked December 2026.*

## The short answer

- **Mostly forms, lists, dashboards, content or CRUD?** Use Django templates with htmx. Add Alpine.js or Stimulus for small client-side behavior.
- **One or two complex widgets** (a drag-and-drop board, a rich editor, a chart builder) **in an otherwise normal app?** Keep templates and mount React, Vue or Svelte components only where you need them.
- **The whole app should feel like an SPA, but you don't want to build and secure an API?** Look at Inertia.js.
- **Several clients** (web, mobile, third-party integrations) or **separate frontend and backend teams?** Build an API with Django REST Framework or Django Ninja, plus a separate frontend.

If you're unsure, start with the first option. Moving from templates to islands later is easy. Pulling a full SPA back into templates usually isn't.

## Can Django be used for frontend?

Yes. Django ships a full template engine, forms, sessions, CSRF protection and static file handling. A Django app that renders HTML on the server is a complete web application with no JavaScript framework at all.

The "Django is backend only" idea mostly comes from projects that use Django purely as an API for a separate React or Vue app. That's one valid setup, not the default.

## Option 1: Django templates + htmx

[htmx](https://htmx.org/) lets an HTML element make a request and swap the response into the page. Your views keep returning HTML, so you skip JSON serializers and client-side state.

Since **Django 6.0**, the template language has built-in [template partials](https://docs.djangoproject.com/en/6.0/ref/templates/language/#template-partials). That makes htmx much tidier: one template defines the whole page and a named fragment, and the view decides which one to render.

Here's a live project search:

```django
{# templates/projects/search.html #}
{% extends "base.html" %}

{% block content %}
  <input type="search" name="q" value="{{ q }}"
         hx-get="{% url 'project-search' %}"
         hx-trigger="input changed delay:300ms"
         hx-target="#results"
         hx-push-url="true">

  {% partialdef results inline %}
    <ul id="results">
      {% for project in projects %}
        <li>{{ project.title }}</li>
      {% empty %}
        <li>No projects found.</li>
      {% endfor %}
    </ul>
  {% endpartialdef %}
{% endblock %}
```

```python
# views.py
from django.shortcuts import render
from django.utils.cache import patch_vary_headers

from .models import Project


def project_search(request):
    q = request.GET.get("q", "")
    projects = Project.objects.filter(title__icontains=q)[:20] if q else Project.objects.none()

    template = "projects/search.html"
    if request.headers.get("HX-Request"):
        template += "#results"  # render only the partial

    response = render(request, template, {"projects": projects, "q": q})
    patch_vary_headers(response, ["HX-Request"])  # full page and fragment share a URL
    return response
```

A normal visit gets the full page. An htmx request (which sends `HX-Request: true`) gets just the `<ul>`. The `inline` argument renders the partial in place on the full page, so you don't duplicate any markup. The `Vary` header stops a cache from serving the fragment to someone loading the page directly.

For POST requests, htmx has to send Django's CSRF token. The [django-htmx docs](https://django-htmx.readthedocs.io/en/latest/tips.html) recommend setting it once on `<body>`:

```django
<body hx-headers='{"x-csrftoken": "{{ csrf_token }}"}'>
```

[django-htmx](https://django-htmx.readthedocs.io/) is optional, but its middleware adds `request.htmx`, which reads better than checking headers by hand.

**Good fit:** admin-style apps, SaaS dashboards, internal tools, content sites. **Weak fit:** offline-first apps, or interfaces with a lot of client-only state (think Figma).

**In the catalog:** [NetBox](https://builtwithdjango.com/projects/netbox) bundles htmx and has dedicated htmx views and templates in its [repository](https://github.com/netbox-community/netbox).

## Option 2: Add Alpine.js or Stimulus for client-side behavior

htmx handles server round trips. Some behavior shouldn't need a request at all: dropdowns, tabs, modals, copy-to-clipboard, a character counter.

- **[Alpine.js](https://alpinejs.dev/)** puts behavior right in your markup (`x-data`, `x-show`, `@click`). It's fast to write and good for small, local interactions.
- **[Stimulus](https://stimulus.hotwired.dev/)** connects small JavaScript controller classes to HTML with `data-controller` attributes. Code lives in `.js` files instead of attributes, which scales better once the behavior grows.

```django
<div x-data="{ open: false }">
  <button type="button" @click="open = !open">Filters</button>
  <div x-show="open">{% include "projects/_filters.html" %}</div>
</div>
```

Stimulus often comes with **[Turbo](https://turbo.hotwired.dev/)**, which turns normal link clicks and form submissions into fetch requests and swaps the page body. Your app feels like an SPA while Django keeps rendering every page.

**In the catalog:** [linkding](https://builtwithdjango.com/projects/linkding), the self-hosted bookmark manager, uses Turbo with Django templates. Built with Django itself renders Django templates with Stimulus, Turbo and Alpine.js.

## Option 3: React, Vue or Svelte "islands" inside Django templates

Sometimes one screen needs a real component framework: a kanban board, a spreadsheet-like grid, a complex form builder. You don't have to turn the whole app into an SPA to get one.

Django renders the page and mounts a component into one element. Pass the initial data with the built-in [`json_script`](https://docs.djangoproject.com/en/6.1/ref/templates/builtins/#json-script) filter. It escapes the output, so user content can't break out of the `<script>` tag:

```django
{% load django_vite %}

<div id="project-board"></div>
{{ board_props|json_script:"project-board-props" }}

{% vite_asset "src/project-board.jsx" %}
```

```jsx
// src/project-board.jsx
import { createRoot } from "react-dom/client";
import ProjectBoard from "./ProjectBoard";

const props = JSON.parse(document.getElementById("project-board-props").textContent);
createRoot(document.getElementById("project-board")).render(<ProjectBoard {...props} />);
```

[django-vite](https://github.com/MrBin99/django-vite) connects Vite to Django's templates. In development, `{% vite_hmr_client %}` and `{% vite_asset %}` load from the Vite dev server with hot reload. In production they read Vite's manifest and point at your built, hashed files. The same pattern works for Vue (`createApp(...).mount(...)`) and Svelte (`mount(...)`).

Keep authentication simple: the island runs on a page Django already rendered, so it can call your own endpoints with the session cookie. Send the CSRF token on writes, either read from the `csrftoken` cookie [as Django's docs describe](https://docs.djangoproject.com/en/6.1/howto/csrf/#using-csrf-protection-with-ajax) or passed in through `json_script`.

**Good fit:** a mostly server-rendered app with a few complex screens. **Watch out for:** islands that keep spreading until you're maintaining two architectures. Once most pages are islands, consider Option 4 or 5.

## Option 4: Inertia.js — SPA feel without an API

[Inertia](https://inertiajs.com/) sits between "templates" and "separate SPA". Django still owns routing, controllers, auth and validation. But your views return **page components with props** instead of HTML, and React, Vue or Svelte renders them client-side.

With the official [inertia-django](https://github.com/inertiajs/inertia-django) adapter, a view looks like this:

```python
from inertia import inertia

from .models import Project


@inertia("Projects/Index")
def project_index(request):
    return {"projects": list(Project.objects.values("id", "title", "slug"))}
```

You get client-side navigation and component-based UI with no REST or GraphQL API to design, version and secure. You do take on a JavaScript build and the Inertia protocol. Also, every prop you return is sent to the browser, so return only what the page needs.

**Good fit:** a team that wants React or Vue for the whole UI and has one web client. **Weak fit:** when you also need a public API or a mobile app. You'll build the API anyway, so Option 5 may be simpler.

## Option 5: A separate SPA or Next.js frontend with a Django API

This is the fully decoupled setup. Django exposes an API, built with [Django REST Framework](https://www.django-rest-framework.org/) or [Django Ninja](https://django-ninja.dev/), and a separate frontend app consumes it. That frontend might be a React, Vue or Angular SPA, or a Next.js, Nuxt or SvelteKit app with its own server rendering.

It's the right choice when:

- several clients (web, iOS, Android, partners) share one backend,
- frontend and backend teams deploy independently, or
- you need a frontend framework's server rendering, routing and build tooling across the whole UI.

It costs the most. You now run two applications, and you have to decide **which one owns authentication**. Session cookies work well when both apps share a parent domain. Token-based auth (JWT, OAuth) works across domains but needs careful storage and refresh handling. Either way, **authorization lives in the Django API**. A page that Next.js hides from a user doesn't protect the endpoint behind it. Next.js's own [authentication guide](https://nextjs.org/docs/app/guides/authentication) says the same: auth is something you implement, usually with a library, not something the framework gives you.

**In the catalog:** [Paperless-ngx](https://builtwithdjango.com/projects/paperless-ngx) pairs a Django backend with an Angular app in its `src-ui` directory. [Pinry](https://builtwithdjango.com/projects/pinry) ships a Vue frontend (`pinry-spa`) on top of a Django API. [Saleor](https://builtwithdjango.com/projects/saleor) goes API-first, with a GraphQL API that storefronts and dashboards build on.

## Which JavaScript framework, if you need one?

Once you know you need a component framework (Options 3 to 5), the choice matters less than people think. All of these work with Django:

- **React** has the biggest ecosystem and hiring pool. Use it if you need specific libraries (data grids, editors, design systems) or your team already knows it.
- **Vue** has a gentle learning curve and works well as islands inside templates.
- **Svelte** compiles components ahead of time and has very little boilerplate, which makes small islands pleasant to write.
- **Angular** is a full framework with strong conventions. It's common in larger teams and enterprise apps, and it's what Paperless-ngx uses.
- **Next.js, Nuxt and SvelteKit** are application frameworks with their own server. Pick one only if you've chosen Option 5 and want server rendering in JavaScript.

Choose the one your team will still enjoy maintaining in two years. On a Django project, how much JavaScript you write matters more than which framework you write it in.

## A quick decision checklist

1. Can the screen be built with forms, links and partial page updates? **Templates + htmx.**
2. Does it need instant client-side behavior without data from the server? **Add Alpine.js or Stimulus.**
3. Is there one complex, stateful widget? **Mount an island.**
4. Should the whole UI be built from components, with one web client? **Inertia.**
5. Are there multiple clients, separate teams, or a need for JS server rendering? **API + separate frontend.**

## Next steps

- Browse [open-source projects built with Django](https://builtwithdjango.com/projects/) and read how they wire up their frontends.
- Looking for something to build to practice one of these setups? See our [Django project ideas with real open-source projects to learn from](https://builtwithdjango.com/blog/10-inspiring-django-projects-to-boost-your-skills).
- Setting up a Tailwind build for your templates? Follow our [webpack and Tailwind guide](https://builtwithdjango.com/blog/set-up-webpack-and-tailwind).
