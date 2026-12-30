# /// script
# requires-python = ">=3.11"
# dependencies = ["Django==5.2.20", "fastmcp==4.2.12", "httpx", "uvicorn"]
# ///
"""Run with `uv run --python 3.13 scripts/check_mcp_guide.py`.

Extract the published tutorial snippets into a temporary Django project and
exercise their combined ASGI application over MCP HTTP. No production data,
credentials, or application dependencies are used.
"""

import json
import re
import sys
import tempfile
from pathlib import Path

APP = "account_mcp"


def main():
    article = Path(__file__).resolve().parents[1] / "content/blog/build-a-hosted-mcp-server-in-django-with-fastmcp.md"
    text = article.read_text()
    # The django-mcp-server package installs a top-level `mcp_server` module,
    # so the guide must not tell readers to create an app with that name.
    shell_blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
    assert not any("startapp mcp_server" in block for block in shell_blocks), "Guide must not create an app named mcp_server"
    assert any(f"startapp {APP}" in block for block in shell_blocks), f"Guide should create the {APP} app"
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)

    def snippet(prefix):
        return next(block for block in blocks if block.startswith(prefix))

    with tempfile.TemporaryDirectory(prefix="bwd-mcp-guide-") as directory:
        root = Path(directory)
        app = root / APP
        app.mkdir()
        (app / "__init__.py").write_text("")
        for name, prefix in [
            ("models", "import hashlib"),
            ("auth", "from django.db import close_old_connections"),
            ("server", "from asgiref.sync import sync_to_async\nfrom django.db"),
            ("verifier", "from asgiref.sync import sync_to_async\nfrom fastmcp.server.auth"),
        ]:
            (app / f"{name}.py").write_text(snippet(prefix))
        (root / "test_urls.py").write_text("urlpatterns = []\n")
        sys.path.insert(0, str(root))

        from django.conf import settings

        settings.configure(
            SECRET_KEY="isolated-example-test-only",
            INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", APP],
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": str(root / "db.sqlite3")}},
            ROOT_URLCONF="test_urls",
            ALLOWED_HOSTS=["testserver"],
            USE_TZ=True,
        )
        import django

        django.setup()
        from django.contrib.auth import get_user_model
        from django.core.management import call_command
        from django.db import connections
        from django.utils import timezone
        from account_mcp.models import MCPApiKey
        from starlette.testclient import TestClient

        call_command("migrate", run_syncdb=True, verbosity=0)
        users = get_user_model()
        alice = users.objects.create_user(username="alice", email="alice@example.invalid")
        bob = users.objects.create_user(username="bob", email="bob@example.invalid")
        disabled = users.objects.create_user(username="disabled", is_active=False)
        alice_key, alice_raw = MCPApiKey.create_key(alice)
        _, bob_raw = MCPApiKey.create_key(bob)
        _, disabled_raw = MCPApiKey.create_key(disabled)
        revoked_key, revoked_raw = MCPApiKey.create_key(alice)
        revoked_key.revoked_at = timezone.now()
        revoked_key.save()

        namespace = {}
        exec(snippet("import os\n"), namespace)
        results = []
        with TestClient(namespace["application"]) as client:
            # The exact article uses stateful HTTP: preserve the handshake's
            # session ID and protocol header, rather than bypassing its lifespan.
            headers = {"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-06-18"}

            def rpc(method, params, request_id, extra=None):
                response = client.post(
                    "/mcp/",
                    headers={**headers, **(extra or {})},
                    json={"jsonrpc": "2.0", "id": request_id, "method": method, "params": params},
                )
                assert response.status_code == 200, response.status_code
                if response.headers.get("mcp-session-id"):
                    headers["Mcp-Session-Id"] = response.headers["mcp-session-id"]
                if "text/event-stream" in response.headers.get("content-type", ""):
                    return json.loads(
                        next(line[6:] for line in response.text.splitlines() if line.startswith("data: "))
                    )
                return response.json()

            rpc(
                "initialize",
                {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "guide-check", "version": "1"},
                },
                1,
            )
            for number, (label, raw, expected) in enumerate(
                [
                    ("active owner", alice_raw, "alice"),
                    ("second owner", bob_raw, "bob"),
                    ("missing key", None, None),
                    ("invalid key", "not-a-real-key", None),
                    ("revoked key", revoked_raw, None),
                    ("inactive user", disabled_raw, None),
                ],
                2,
            ):
                extra = {"Authorization": "Bearer " + raw} if raw else {}
                payload = rpc("tools/call", {"name": "get_user_info", "arguments": {}}, number, extra)["result"]
                if expected:
                    assert not payload.get("isError"), payload
                    data = json.loads(payload["content"][0]["text"])
                    assert data["username"] == expected, data
                else:
                    assert payload.get("isError") is True, label
                    assert "@example.invalid" not in json.dumps(payload), label
                results.append(label)
            alice_key.refresh_from_db()
            assert alice_key.last_used_at is not None
            redirect = client.post("/mcp", follow_redirects=False)
            assert redirect.status_code == 307
            # Relative, so a proxy that hides HTTPS cannot downgrade clients to http.
            assert redirect.headers["location"] == "/mcp/"
            listed = rpc("tools/list", {}, 20)["result"]["tools"]
            assert [tool["name"] for tool in listed] == ["get_user_info"], "Guide says tools are listed without a key"

        # Optional endpoint-level key check and the Host/Origin guard.
        from account_mcp.server import mcp
        from account_mcp.verifier import MCPKeyVerifier
        from starlette.applications import Starlette
        from starlette.routing import Mount

        def statuses(cases, **options):
            raw = mcp.http_app(path="/", **options)
            app = Starlette(routes=[Mount("/mcp", app=raw)], lifespan=raw.lifespan)
            body = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "guide-check", "version": "1"},
                },
            }
            accept = {"Accept": "application/json, text/event-stream"}
            with TestClient(app) as client:
                return [client.post("/mcp/", headers={**accept, **extra}, json=body).status_code for extra in cases]

        hosts = [
            {"Host": "example.com"},
            {"Host": "127.0.0.1:8000"},
            {"Host": "other.example"},
            {"Host": "example.com", "Origin": "https://other.example"},
        ]
        assert statuses(hosts) == [200, 200, 200, 200]
        guarded = snippet("raw_mcp_application = mcp.http_app(\n")
        assert "host_origin_protection=True" in guarded and 'allowed_hosts=["example.com"]' in guarded
        assert statuses(hosts, host_origin_protection=True, allowed_hosts=["example.com"]) == [200, 200, 421, 403]
        assert "auth=MCPKeyVerifier()" in snippet("from account_mcp.verifier")
        mcp.auth = MCPKeyVerifier()
        keys = [alice_raw, bob_raw, None, "not-a-real-key", revoked_raw, disabled_raw]
        cases = [{"Authorization": "Bearer " + key} if key else {} for key in keys]
        assert statuses(cases) == [200, 200, 401, 401, 401, 401]
        mcp.auth = None
        # Exercise the reader's actual FastMCP Client snippet against a local
        # Uvicorn socket, including its handshake and result.data contract.
        import contextlib
        import io
        import socket
        import threading
        import time
        from unittest.mock import patch

        import uvicorn

        exec(snippet("import os\n"), namespace)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
            server = uvicorn.Server(uvicorn.Config(namespace["application"], log_level="critical"))
            thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            thread.start()
            try:
                deadline = time.monotonic() + 10
                while not server.started and time.monotonic() < deadline:
                    time.sleep(0.05)
                assert server.started, "Local Uvicorn failed to start"
                code = snippet("import asyncio\n").replace("127.0.0.1:8000", f"127.0.0.1:{port}")
                output = io.StringIO()
                with patch("getpass.getpass", return_value=alice_raw), contextlib.redirect_stdout(output):
                    exec(code, {})
                assert "alice@example.invalid" in output.getvalue()
            finally:
                server.should_exit = True
                thread.join(timeout=10)
                assert not thread.is_alive(), "Local Uvicorn did not stop"
        connections.close_all()
        print(
            f"PASS: {len(results)} tool authorization cases, last_used_at, ASGI lifespan, slash redirect, Host/Origin guard, endpoint key check and real Client snippet"
        )
        import fastmcp

        print(f"Verified with Django {django.get_version()} and FastMCP {fastmcp.__version__}")


if __name__ == "__main__":
    main()
