---
id: 157
created: '2026-06-19 20:12:21.788869+00:00'
modified: '2026-12-30T09:30:00+00:00'
title: Build a Hosted MCP Server in Django With FastMCP
slug: build-a-hosted-mcp-server-in-django-with-fastmcp
status: PB
description: Add a hosted MCP server to a Django app with FastMCP and API keys, then connect Claude, Claude Code,
  Cursor or Codex. Tested on Django 5.2 and 6.1.
unsplashID: ''
icon: ''
level: BEGINNER
type: TUTORIAL
tag_list:
- id: 1
  name: Django
  slug: django
- id: 209
  name: MCP
  slug: mcp
- id: 210
  name: FastMCP
  slug: fastmcp
- id: 211
  name: AI
  slug: ai
author: 1
---
MCP servers are most useful when they let an AI assistant work with real app data safely.

A good example is [OpenBudget](https://www.openbudget.sh/). It connects financial data to AI tools so a user can ask useful questions about their own spending, balances, and transactions. That is the kind of MCP use case that makes sense: the app already has the data, the user already has an account, and the AI assistant needs a safe way to ask for structured information.

Django is a strong fit for this. Most [Django apps](https://builtwithdjango.com/projects/) already have users, permissions, database models, admin tools, and production deployment habits. You do not need to build a separate backend for AI agents. You can add a small hosted MCP server inside the Django app you already have.

This post shows the beginner-friendly version: a hosted MCP endpoint at `/mcp`, built with the standalone `fastmcp` package, using an API key to identify the current user when a tool is called, and exposing one simple tool: `get_user_info`.

## What we are building

The final shape looks like this:

```text
AI client -> https://example.com/mcp -> FastMCP -> Django User/database
```

The MCP server will:

* live in its own Django app called `account_mcp`
* run as a hosted HTTP endpoint at `/mcp`
* use an API key to identify the current user
* expose a `get_user_info` tool
* return safe account data for that user

This guide does not assume your project has a separate API app or Django REST Framework. It assumes a normal Django project with a normal user model. If you are starting from scratch, start with the [basic Django project setup guide](https://builtwithdjango.com/blog/basic-django-setup) first.

## FastMCP or the django-mcp-server package?

There are two common ways to add MCP to Django. If you searched for "django-mcp-server", you probably want the second one. They solve slightly different problems.

**This guide: FastMCP mounted next to Django.** You write each tool yourself, decide inside every tool which user is calling, and serve the standalone [`fastmcp`](https://pypi.org/project/fastmcp/) package from Django's ASGI entrypoint. It suits a small set of deliberate tools, such as "show this user's account" or "summarize this user's invoices", where you want the authorization check written out in plain Python.

**The [django-mcp-server](https://github.com/omarbenhamid/django-mcp-server) package.** You add `mcp_server` to `INSTALLED_APPS`, include its URLs and declare toolsets. According to its README, it can expose a model through a `ModelQueryToolset` subclass, turn Django REST Framework views into tools, work on both WSGI and ASGI, and use DRF authentication classes through the `DJANGO_MCP_AUTHENTICATION_CLASSES` setting.

Where the package is the better fit:

* You want to expose several models quickly and are comfortable reviewing each queryset it publishes.
* You already use Django REST Framework and want to reuse those views and authentication classes. The package requires DRF.
* You want to stay on WSGI. This guide's approach needs the ASGI entrypoint.

What we found when we checked it on December 16, 2026:

* The latest PyPI release was 0.5.7, from October 10, 2025. It declares `mcp>=1.8.0` with no upper bound.
* In a fresh Python 3.13 environment, installing `django-mcp-server==0.5.7` resolved `mcp` 2.3.0, the current release, and importing `mcp_server` failed with `ImportError: cannot import name 'FastMCP' from 'mcp.server'`. With `mcp` 1.30.0 installed instead, the import got past that point. If you choose the package, pin `mcp` below 2 or check the project for a newer release first.
* The package installs a top-level Python module called `mcp_server`. With it installed, `python manage.py startapp mcp_server` stops with `CommandError: 'mcp_server' conflicts with the name of an existing Python module`. That is why this guide names its own app `account_mcp`. Earlier versions of this guide used `mcp_server`. If you followed one of them, your app works as it is, but you cannot add the package next to it without renaming the app first. Renaming changes the app label and its database table names, so plan it as its own migration rather than a quick search and replace.

We only checked installation and imports for the package. We did not test its tools, authentication or WSGI support, so treat the README points above as its own description, not our results.

## Step 1: Install FastMCP

Add [FastMCP](https://gofastmcp.com/getting-started/welcome) to your Django project:

```bash
uv add "fastmcp==4.2.12"
```

If you are not using `uv`, use your normal dependency manager:

```bash
pip install "fastmcp==4.2.12"
```

On December 30, 2026, we ran this guide's code with Python 3.13 and FastMCP 4.2.12, on Django 5.2.20 (LTS) and Django 6.1.4. Each key returned only its owner's account. Missing, wrong, revoked and disabled-account keys returned an error without account fields.

If you followed an earlier version of this guide, which pinned FastMCP 2.14.7 or 4.2.7, the models, authentication and tool code are the same. Update the pin, change the redirect in Step 6 to the shorter version, and repeat the tool-call checks in Step 7.

The pin gives you a reproducible starting point, not a reason to skip future security updates. Test the workflow again when upgrading. This guide uses the standalone `fastmcp` package, not `mcp.server.fastmcp`, and imports it like this:

```python
from fastmcp import FastMCP
```

A hosted MCP server uses [MCP Streamable HTTP](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports), so it should be deployed through [Django's ASGI entrypoint](https://docs.djangoproject.com/en/stable/howto/deployment/asgi/). If your project currently uses WSGI, keep reading. There is a short deployment section below.

## Step 2: Create a Django app for MCP

Create a new Django app:

```bash
python manage.py startapp account_mcp
```

Add it to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "account_mcp",
]
```

The exact folder layout does not matter. For a beginner guide, a root-level `account_mcp` app is easiest to understand. If your project uses a different layout, keep the imports consistent with your own project.

Avoid naming this app `mcp_server`. The django-mcp-server package installs a module with that name, so `startapp` refuses it when the package is present, and the two would clash if you added the package later.

A simple layout:

```text
my_project/
  asgi.py
  settings.py
  urls.py
account_mcp/
  __init__.py
  admin.py
  apps.py
  auth.py
  models.py
  server.py
manage.py
```

## Step 3: Add a simple API key model

If your app already has API keys, you can reuse them. But many beginner Django apps do not.

The simplest safe setup is a small API key model linked to Django's user model. Store a hash of the key, not the raw key.

In `account_mcp/models.py`:

```python
import hashlib
import secrets

from django.conf import settings
from django.db import models
from django.utils import timezone


class MCPApiKey(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, default="MCP key")
    prefix = models.CharField(max_length=16, db_index=True)
    key_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} for {self.user}"

    @staticmethod
    def hash_key(raw_key: str) -> str:
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    @classmethod
    def create_key(cls, user, name="MCP key"):
        raw_key = "mcp_" + secrets.token_urlsafe(32)
        key = cls.objects.create(
            user=user,
            name=name,
            prefix=raw_key[:16],
            key_hash=cls.hash_key(raw_key),
        )
        return key, raw_key

    def mark_used(self):
        self.last_used_at = timezone.now()
        self.save(update_fields=["last_used_at"])
```

Create and run the migration:

```bash
python manage.py makemigrations account_mcp
python manage.py migrate
```

You now need a way to create a key for a user. For a first version, a Django shell command is enough:

```bash
python manage.py shell
```

```python
from django.contrib.auth import get_user_model
from account_mcp.models import MCPApiKey

User = get_user_model()
user = User.objects.get(email="you@example.com")
key, raw_key = MCPApiKey.create_key(user, name="Claude")
print(raw_key)
```

Show the raw key only once. After that, only the hash is stored.

## Step 4: Authenticate MCP requests with the API key

Create `account_mcp/auth.py`:

```python
from django.db import close_old_connections
from django.utils import timezone
from starlette.datastructures import Headers

from account_mcp.models import MCPApiKey


def get_bearer_token(headers: Headers) -> str:
    authorization = headers.get("authorization", "")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() == "bearer" and token.strip():
        return token.strip()
    return ""


def authenticate_mcp_headers(headers: Headers):
    """Return the authenticated Django user, or None."""
    close_old_connections()
    try:
        raw_key = get_bearer_token(headers)
        if not raw_key:
            return None

        key_hash = MCPApiKey.hash_key(raw_key)
        api_key = (
            MCPApiKey.objects.select_related("user")
            .filter(key_hash=key_hash, revoked_at__isnull=True)
            .first()
        )
        if api_key is None or not api_key.user.is_active:
            return None

        api_key.last_used_at = timezone.now()
        api_key.save(update_fields=["last_used_at"])
        return api_key.user
    finally:
        close_old_connections()
```

This lookup deliberately rejects revoked keys and inactive users. Because it is a custom API-key check, Django's normal login backend does not make the inactive-user decision for us. If your custom user model uses a different suspension policy, enforce that policy here. See Django's [`is_active` documentation](https://docs.djangoproject.com/en/5.2/ref/contrib/auth/#django.contrib.auth.models.User.is_active).

The important rule: do not let the model pass `user_id` as a tool argument. The server should figure out the user from the API key.

Bad:

```python
@mcp.tool()
def get_user_info(user_id: int) -> dict:
    ...
```

Good:

```python
@mcp.tool()
def get_user_info() -> dict:
    user = authenticate_current_request()
    ...
```

The AI client can ask for data. Django decides which user's data it is allowed to see.

## Step 5: Create the FastMCP server

Create `account_mcp/server.py`:

```python
from asgiref.sync import sync_to_async
from django.db import close_old_connections
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_http_request

from account_mcp.auth import authenticate_mcp_headers

mcp = FastMCP(
    name="My Django App",
    instructions=(
        "Use this MCP server to access account information for the "
        "authenticated user. Authenticate with Authorization: Bearer <api_key>."
    ),
)


def load_user_info(headers) -> dict:
    # Keep authentication, ORM access and serialization in the same sync call.
    close_old_connections()
    try:
        user = authenticate_mcp_headers(headers)
        if user is None:
            raise PermissionError("Missing, invalid or disabled MCP API key.")
        return {
            "id": user.id,
            "username": user.get_username(),
            "email": user.email,
            "date_joined": user.date_joined.isoformat() if user.date_joined else None,
        }
    finally:
        close_old_connections()


@mcp.tool(
    name="get_user_info",
    description="Return account details for the authenticated Django user.",
)
async def get_user_info() -> dict:
    request = get_http_request()
    return await sync_to_async(load_user_info, thread_sensitive=True)(request.headers)
```

The tool reads the HTTP request in the async context, then runs the entire database operation through Django’s [`sync_to_async` adapter](https://docs.djangoproject.com/en/5.2/topics/async/#async-safety). That includes authentication and serialization, so a lazy model lookup does not escape back onto the event loop. A plain synchronous tool function is not enough to guarantee thread-pool execution across FastMCP versions. Do not disable Django’s async-safety checks to make the example work.

Only return fields you are comfortable exposing to an AI client. If you do not want to expose `email`, remove it.

## Step 6: Mount the MCP server at `/mcp`

Now wire FastMCP into your Django ASGI app. FastMCP's [HTTP deployment docs](https://gofastmcp.com/deployment/http) show the same `http_app()` pattern for hosted servers.

In `my_project/asgi.py`:

```python
import os

from django.core.asgi import get_asgi_application
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.routing import Mount, Route

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "my_project.settings")

django_application = get_asgi_application()

from account_mcp.server import mcp  # noqa: E402

raw_mcp_application = mcp.http_app(path="/")


def redirect_mcp(request: Request) -> RedirectResponse:
    return RedirectResponse("/mcp/", status_code=307)


application = Starlette(
    routes=[
        Route("/mcp", endpoint=redirect_mcp, methods=["GET", "POST", "DELETE"]),
        Mount("/mcp", app=raw_mcp_application),
        Mount("/", app=django_application),
    ],
    lifespan=raw_mcp_application.lifespan,
)
```

Replace `my_project.settings` with your actual settings module.

A few details matter here:

* `/mcp` redirects to `/mcp/` so clients do not fail on a missing trailing slash. The redirect uses a relative path on purpose. Earlier versions of this guide built a full URL from the request. Behind an HTTPS proxy that Uvicorn was not told to trust, that sent clients to `http://example.com/mcp/`.
* Django still handles the rest of the site.
* FastMCP handles the MCP endpoint.
* The FastMCP lifespan is passed to Starlette. Do not skip that.

Django's session middleware, login decorators and CSRF middleware do not protect the mounted FastMCP app, and neither does `ALLOWED_HOSTS`. In production, use HTTPS and keep checking permissions inside every tool. Then turn on FastMCP's own [Host and Origin check](https://gofastmcp.com/deployment/http), which is off by default for `http_app()`:

```python
raw_mcp_application = mcp.http_app(
    path="/",
    host_origin_protection=True,
    allowed_hosts=["example.com"],
)
```

Use the hostname your clients connect to. With this setting, a request for another hostname got a 421 response in our test, a request with a foreign `Origin` header got a 403, and requests to `127.0.0.1` still worked. Without it, all of them were accepted. If a browser app on another site calls your endpoint directly, list that site in `allowed_origins`.

## Step 7: Run it locally

Run the Django app through an ASGI server:

```bash
uv add uvicorn
uv run uvicorn my_project.asgi:application --reload
```

Or with `pip`:

```bash
pip install uvicorn
uvicorn my_project.asgi:application --reload
```

Your MCP endpoint should now be available at:

```text
http://127.0.0.1:8000/mcp/
```

Use your MCP client with:

```text
Endpoint: http://127.0.0.1:8000/mcp/
Header: Authorization: Bearer YOUR_MCP_API_KEY
```

The client has to support a custom bearer header, because this example does not implement OAuth. Step 8 has the settings for Claude Code, Claude, Cursor and Codex. Point the client directly at `/mcp/` so it does not depend on the redirect.

A successful `get_user_info` call should return JSON for the user who owns the API key. If the key is missing or wrong, the tool should return an authentication error.

### Check a real tool call before deploying

Save this as `check_mcp.py` in your project. It uses a hidden terminal prompt rather than putting the key in the command or source file:

```python
import asyncio
from getpass import getpass

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


async def main():
    transport = StreamableHttpTransport(
        "http://127.0.0.1:8000/mcp/",
        headers={"Authorization": "Bearer " + getpass("MCP API key: ")},
    )
    async with Client(transport) as client:
        result = await client.call_tool("get_user_info", {})
        print(result.data)


asyncio.run(main())
```

With Uvicorn still running, run `uv run python check_mcp.py` in another terminal. Check that the returned account is the key owner. Use test accounts: the output contains account information.

Then try a wrong key, revoke a test key, and disable a test user. Each tool call must fail without returning account fields. A second user's key must return only that second user's account. Opening the URL in a browser or listing tools is not this test: authentication in this example happens inside the tool, so a successful MCP handshake does not prove that account access is protected.

If you see `SynchronousOnlyOperation`, check that all ORM work remains inside `load_user_info`. If startup reports that the task group is not initialized, check the lifespan wiring in Step 6. A 404 can mean the request reached Django's WSGI process rather than the combined ASGI application.


## Step 8: Connect Claude Code, Claude, Cursor or Codex

Replace `https://example.com/mcp/` with your own address. For a local test, use `http://127.0.0.1:8000/mcp/` in a client that runs on your computer, such as Claude Code. The Claude apps cannot reach it. Keep the key in an environment variable so it does not end up in a file you commit:

```bash
export MY_DJANGO_MCP_KEY="mcp_..."
```

### Claude Code

Save this as `.mcp.json` in the project where you run Claude Code:

```json
{
  "mcpServers": {
    "my-django-app": {
      "type": "http",
      "url": "https://example.com/mcp/",
      "headers": {
        "Authorization": "Bearer ${MY_DJANGO_MCP_KEY}"
      }
    }
  }
}
```

Keep the `"type": "http"` line. According to the [Claude Code MCP docs](https://code.claude.com/docs/en/mcp), an entry with a `url` and no `type` is skipped as a configuration error.

Then ask for something that needs the tool, such as "Call get_user_info from my-django-app". We did this with the same server entry and a local address in Claude Code 2.1.337: the right key returned its owner's account, and a wrong key returned "Missing, invalid or disabled MCP API key."

**"Connected" does not mean the key works.** `claude mcp list` showed `✔ Connected` for our server with a wrong key too. The server accepts the connection, and the key is only read when a tool runs. Make a real tool call before you trust the setup, or reject bad keys earlier as shown below.

### Claude on the web, desktop and mobile

Add your server as a custom connector: open the connectors page, choose **Add custom connector**, enter `https://example.com/mcp/`, set the sign-in method to **API key**, paste the key and send it as `Authorization: Bearer`. These steps come from [Claude's connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp). We have not tested them against this server.

Two limits from the same guide matter here:

* Claude connects from Anthropic's servers, even when you use the desktop app. A server on `127.0.0.1` or behind a VPN will not connect without extra setup, and the address must use HTTPS on port 443.
* On a Team or Enterprise plan, a connector with an API key gives everyone who uses it that key's access. With this guide's design, they would all see the key owner's account.

### Cursor

Save this as `.cursor/mcp.json` in your project, or `~/.cursor/mcp.json` for every project:

```json
{
  "mcpServers": {
    "my-django-app": {
      "url": "https://example.com/mcp/",
      "headers": {
        "Authorization": "Bearer ${env:MY_DJANGO_MCP_KEY}"
      }
    }
  }
}
```

Cursor writes the variable as `${env:NAME}`, not `${NAME}`. The format comes from [its MCP docs](https://cursor.com/docs/mcp), which now call the product Grok Build but still use the `.cursor` folder. We have not run it in Cursor.

### Codex

```bash
codex mcp add my-django-app --url https://example.com/mcp/ \
  --bearer-token-env-var MY_DJANGO_MCP_KEY
```

Pass the variable's name, not the key. Codex CLI 0.177.3 saved the server and listed it with bearer token authentication. We did not make a tool call from Codex.

### Reject a bad key before any tool runs

So far, anyone who finds the address can connect and list your tools without a key. They cannot read account data, but they can see tool names and descriptions. To close that, let FastMCP check the key on every request. Create `account_mcp/verifier.py`:

```python
from asgiref.sync import sync_to_async
from fastmcp.server.auth import AccessToken, TokenVerifier
from starlette.datastructures import Headers

from account_mcp.auth import authenticate_mcp_headers


class MCPKeyVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        headers = Headers({"authorization": f"Bearer {token}"})
        user = await sync_to_async(authenticate_mcp_headers, thread_sensitive=True)(headers)
        if user is None:
            return None
        return AccessToken(token=token, client_id=str(user.pk), scopes=[])
```

In `account_mcp/server.py`, import it and pass it to the server:

```python
from account_mcp.verifier import MCPKeyVerifier

mcp = FastMCP(
    name="My Django App",
    auth=MCPKeyVerifier(),
    instructions="Use this server to read the authenticated user's account.",
)
```

A missing, wrong, revoked or disabled-account key now gets a 401 response before it reaches a tool, and Claude Code no longer reports that server as connected. Leave the check inside `get_user_info` in place: the tool still needs to know which user is calling. The cost is one more key lookup per request.

## If your deployment uses WSGI

Many beginner Django apps are deployed with WSGI. A common command looks like this:

```bash
gunicorn my_project.wsgi:application
```

For a hosted MCP server, ASGI is the better fit because FastMCP exposes an ASGI HTTP app. You usually do not need to rewrite your Django app. You mostly need to change the server entrypoint from `wsgi` to `asgi` and use [Uvicorn workers](https://uvicorn.dev/).

Install the ASGI server dependencies:

```bash
uv add uvicorn gunicorn uvicorn-worker
```

If you use `pip`:

```bash
pip install uvicorn gunicorn uvicorn-worker
```

Then change the process command to:

```bash
gunicorn my_project.asgi:application -k uvicorn_worker.UvicornWorker
```

If you use a `Procfile`, it may change from:

```text
web: gunicorn my_project.wsgi:application
```

to:

```text
web: gunicorn my_project.asgi:application -k uvicorn_worker.UvicornWorker
```

If you use Docker, update the container command the same way.

If you later run multiple web workers or multiple app instances, make the MCP app stateless:

```python
raw_mcp_application = mcp.http_app(path="/", stateless_http=True)
```

If you turned on the Host and Origin check in Step 6, keep those arguments in the same call.

That avoids tying an MCP session to one in-memory worker.

## Keep the MCP path intact behind Nginx

When Nginx forwards requests to this combined ASGI app, preserve `/mcp/` in the upstream URL. Starlette needs that prefix to select the MCP mount. If the proxy removes it first, the request reaches Django at `/` instead; the MCP client can receive a 404 even though the ASGI process is running.

Here is a **local HTTP check**, not a complete production configuration. Keep the `stateless_http=True` change above, then run two Uvicorn workers. This command uses [Uvicorn's documented proxy-header settings](https://uvicorn.dev/deployment/), checked with Uvicorn 0.38.0:

```bash
uv run uvicorn my_project.asgi:application --host 127.0.0.1 --port 8000 \
  --workers 2 --proxy-headers --forwarded-allow-ips 127.0.0.1
```

Add the following `server` block inside Nginx's `http` context. It uses the [Nginx proxy module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html), checked with Nginx 1.22.1. Choose unused local ports before starting either service.

```nginx
server {
    listen 127.0.0.1:8080;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_buffering off;
    }
}
```

There is **no URI after the port** in `proxy_pass`. In particular, do not copy a `location /mcp/` block with `proxy_pass http://127.0.0.1:8000/;` into this setup: that combination replaces `/mcp/` with `/`. Nginx documents this [URI replacement behavior](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass).

Change the URL in `check_mcp.py` to `http://127.0.0.1:8080/mcp/` and run the real tool call again. Repeat the missing, wrong, revoked and disabled-account checks through the proxy, not just against port 8000. A normal Django page should still work through port 8080 too.

Built with Django checked this routing in October 2026 with Python 3.13.15, Django 5.2.18 and FastMCP 2.14.7; the December 2026 tests called Uvicorn directly and did not repeat the Nginx setup. In the October check, both test accounts received only their own data, rejected keys returned no account fields, and repeated tool calls worked with two workers. Removing the mount prefix reproduced a 404. These are functional checks, not a load test or a claim that every MCP session feature works across workers.

The header settings assume **one local proxy**. Nginx replaces incoming forwarded headers, and Uvicorn trusts only connections from `127.0.0.1`. Do not replace that allowlist with `*`; a container network or an additional load balancer needs its own explicit trust configuration.

For production, terminate HTTPS at your trusted edge, restrict direct access to the upstream process, retain your static-file routing, and set timeouts for your workload. The local check did not test TLS, static delivery or streaming latency. `proxy_buffering off` follows Nginx's documented response behavior; verify long-running tools and streaming notifications separately before relying on them.

If you need a platform-specific setup, email [Rasul@builtwithdjango.com](mailto:Rasul@builtwithdjango.com) with your deployment details.
