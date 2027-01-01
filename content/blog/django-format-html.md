---
id: 169
created: '2027-01-01T09:30:00+00:00'
modified: '2027-01-01T09:30:00+00:00'
title: 'Django format_html: Examples, Errors and the Django 6 Change'
slug: django-format-html
status: PB
description: "How to use Django's format_html, why it raises \"args or kwargs must be provided\" on Django 6, and a script that finds the calls you need to fix."
level: INTERMEDIATE
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
author: 1
---
`format_html()` builds a small piece of HTML in Python and escapes the values you put into it. You write the HTML with `{}` where each value goes, and pass the values separately:

```python
from django.utils.html import format_html

format_html('<a href="{}">{}</a>', "/projects/", "Tom & Jerry")
# <a href="/projects/">Tom &amp; Jerry</a>
```

If you came here because of `TypeError: args or kwargs must be provided.`, a call in your code has no values after the HTML. Django 5 only warned about that, and Django 6.0 made it an error. [Here's the fix](#fix-args-or-kwargs-must-be-provided).

We ran the examples on Django 5.2.20 and 6.1.4. Looking for a tool that tidies up template files instead? That's our [Django template formatter](https://builtwithdjango.com/tools/format-html/).

## Fix "args or kwargs must be provided"

The right fix depends on whether the HTML contains a value.

**The HTML has a value in it.** An f-string or `.format()` puts the value in before `format_html()` sees it, so nothing gets escaped. Pass the value as an argument:

```python
# Before: on Django 5.2 this warns and doesn't escape name
format_html(f"<b>{name}</b>")
format_html("<b>{}</b>".format(name))

# After
format_html("<b>{}</b>", name)
```

This was a security problem before it was an error. With `name` set to `<script>alert(1)</script>`, both "before" lines returned a working script tag on Django 5.2.

**The HTML never changes.** There's nothing to escape, so use `mark_safe()`:

```python
from django.utils.safestring import mark_safe

mark_safe('<span class="ok">Paid</span>')
```

If you had doubled any braces for `format_html()`, as in `{{color:red}}`, make them single again. `mark_safe()` leaves the text as it is.

Don't use `mark_safe()` on the first kind. `mark_safe(f"<b>{name}</b>")` makes the error go away and leaves the script tag in. Adding a dummy argument to the f-string does the same.

## Find these calls before you upgrade

On Django 5.2, you can turn on warnings when you run your tests:

```bash
python -Wa manage.py test
```

That only reports lines your tests run, and code for the admin often has no tests. This script reads the source instead. Save it as `find_format_html.py`:

```python
import ast
import sys
from pathlib import Path

SKIP = {".venv", "venv", "site-packages", "node_modules"}

for path in sorted(Path(sys.argv[1]).rglob("*.py")):
    if SKIP & set(path.parts):
        continue
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        print(f"{path}: skipped, could not be parsed")
        continue
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        name = getattr(node.func, "attr", getattr(node.func, "id", None))
        if name != "format_html":
            continue
        first = node.args[0]
        if isinstance(first, ast.Starred):
            continue
        built = isinstance(first, (ast.JoinedStr, ast.BinOp)) or (
            isinstance(first, ast.Call) and getattr(first.func, "attr", None) == "format"
        )
        if len(node.args) == 1 and not node.keywords:
            print(f"{path}:{node.lineno}: no arguments, TypeError on Django 6.0 and later")
        elif built:
            print(f"{path}:{node.lineno}: format string is built at runtime, check what goes into it")
```

Run it on your project folder with the Python version your project uses:

```bash
python find_format_html.py .
```

The second message isn't always a bug. It points at HTML that was put together before the call, which is only safe if none of it comes from a user. The script misses some cases: a call made under another name (`import format_html as fh`), and HTML that was built on an earlier line and passed in as a variable.

[django-upgrade](https://github.com/adamchainz/django-upgrade) can rewrite some of these for you. With `--target-version 6.0`, version 1.33.0 fixed our `.format()` calls. It left the f-string and the fixed HTML alone, so you still have to change those yourself.

### What we found in 24 open-source projects

We ran the script on the 24 projects in our list of [websites and apps built with Django](https://builtwithdjango.com/projects/#django-website-examples), at the versions we saved on December 22, 2026. A separate count found `format_html()` in eighteen of them, outside tests and migrations. Three of those have calls with no arguments, seven calls in total, and all seven build HTML for the admin.

Two show what the change looks like in practice:

- **The error takes down a whole page.** [MediaCMS](https://builtwithdjango.com/projects/mediacms) is on Django 5.2 and [builds a "Success" or "Failed" badge](https://github.com/mediacms-io/mediacms/blob/bc09f24a3bd327d0750ee31f7ca8f061a1298669/lti/admin.py#L132-L135) for a list in the admin. Nothing is wrong today. We put the same kind of badge in a test admin on Django 6.1, and the list page failed with a 500 error.
- **The error hides.** [OpenStax](https://builtwithdjango.com/projects/openstax) already [requires Django 6.0](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/requirements/base.txt#L7). One of its [admin links](https://github.com/openstax/openstax-cms/blob/75c4d926ebf91eac16ebcab84524dfa1515d31cb/errata/models.py#L226-L231) is built with `.format()` inside a `try` block that returns `None` on any error. In our test admin, code written that way showed the link on Django 5.2. On 6.1, the detail page, which is where OpenStax uses it, showed the word `None` instead. A list page showed a dash. Nothing was logged.

We read their code and copied the pattern. We didn't run either project.

## Use format_html in the Django admin

The admin escapes whatever your method returns, so a plain string with a link in it shows up as visible `<a href=...>` text. Return `format_html()` and it becomes a link:

```python
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html


class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "customer_link"]

    @admin.display(description="Customer", ordering="customer__username")
    def customer_link(self, order):
        url = reverse("admin:auth_user_change", args=[order.customer_id])
        return format_html('<a href="{}">{}</a>', url, order.customer)
```

This example assumes every order has a customer and that you use Django's own user model. If a customer's name contains `<i>eve</i>`, the admin shows exactly that text, not italics. If you still have `allow_tags = True` somewhere, it does nothing: Django [removed it in 2.0](https://docs.djangoproject.com/en/6.1/releases/2.0/#features-removed-in-2-0).

The same call works for a link in a message:

```python
messages.success(request, format_html('Saved <a href="{}">{}</a>.', url, title))
```

The link survives the redirect to the next page, whether Django keeps the message in a cookie or in the session.

## Build a list with format_html_join

Joining the pieces yourself loses the "safe" mark, and the tags get escaped the second time:

```python
links = ", ".join(format_html("<b>{}</b>", tag) for tag in ["api", "admin"])
format_html("<p>{}</p>", links)
# <p>&lt;b&gt;api&lt;/b&gt;, &lt;b&gt;admin&lt;/b&gt;</p>
```

`format_html_join()` takes the separator, the HTML for one item, and the values for each item:

```python
from django.utils.html import format_html, format_html_join

links = format_html_join(", ", "<b>{}</b>", ((tag,) for tag in ["api", "admin"]))
format_html("<p>{}</p>", links)
# <p><b>api</b>, <b>admin</b></p>
```

Each item has to be a tuple or a list, even with one value, which is why it says `(tag,)`. With plain `tag`, you'd get only the first letter of each word and no error. Since Django 5.2 it can also be a dictionary, for HTML with names like `{title}` in it. The separator is escaped too, so to put `<br>` between items, pass `mark_safe("<br>")`.

## Other errors and surprises

| What you see | Why | Fix |
|---|---|---|
| `KeyError: 'color'` | Braces in CSS or JavaScript are read as a placeholder | Double them: `.a{{color:red}}` |
| `ValueError: Unknown format code 'f'` | Values become text before formatting, so `{:.2f}` can't work | Format the number first: `f"{price:.2f}"` |
| Visible `<b>` tags on the page | A plain string was added to the result, or a string method such as `.strip()` was called on it | Put everything in one `format_html()` call |
| `None` on the page | `None` is turned into text | Check for it before the call |

## What format_html doesn't protect

It escapes `<`, `>`, `&` and both kinds of quotes. That's enough for text and for attributes in quotes. It isn't enough here:

- **Links from users.** `format_html('<a href="{}">Site</a>', url)` accepts `javascript:alert(1)` as the URL. Check that it starts with `https://` or `http://` first. A [`URLField`](https://docs.djangoproject.com/en/6.1/ref/validators/#urlvalidator) rejects `javascript:` links when a form is validated (it also allows `ftp://`), but not when you call `save()` yourself.
- **Values already marked safe.** They aren't escaped again, so never call `mark_safe()` on something a user typed before passing it in.
- **Attributes without quotes.** With `<a title={}>`, a value containing a space can add a new attribute, such as `onmouseover`. Always write `title="{}"`.
- **JavaScript.** The browser turns `&#x27;` back into a quote before it runs an `onclick`, so an escaped value can still break out of the string. Don't put user input in `style` or `srcdoc` either, even in quotes. Put the value in a `data-` attribute, or use [`json_script`](https://docs.djangoproject.com/en/6.1/ref/utils/#django.utils.html.json_script) for larger data.
- **HTML written by users.** To keep their bold text and drop their scripts, you need an HTML sanitizer. `format_html()` would show the tags as text, and `mark_safe()` would let everything through.

## When to use a template instead

`format_html()` is good for one link, badge or message. Once there's a loop or an `if` in the HTML, a template is easier to read and escapes values by default. In Python, [`render_to_string()`](https://docs.djangoproject.com/en/6.1/topics/templates/#django.template.loader.render_to_string) gives you the result as text that's already marked safe.

After an upgrade to Django 6, open the admin list and detail pages that use these methods and look for links that turned into a dash or the word `None`. Your tests may not notice those.
