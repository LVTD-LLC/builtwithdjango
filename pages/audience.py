"""Public aggregates only. Never cache subscriber records or analytics credentials."""

import json
import re
from datetime import datetime

import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

DASHBOARD = "https://us.posthog.com/shared/_hc2z5CpoLh2IykzoQ6wf_0p391pBg"


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Invalid audience count")
    return value


def traffic():
    # Read the same exported snapshot as a signed-out dashboard visitor.
    # This avoids giving the web process a personal analytics API key.
    response = requests.get(DASHBOARD, timeout=3)
    response.raise_for_status()
    match = re.search(r'<script id="posthog-exported-data" type="application/json">(.*?)</script>', response.text, re.S)
    if not match:
        raise ValueError("Missing dashboard export")
    dashboard = json.loads(json.loads(match[1]))["dashboard"]
    for tile in dashboard["tiles"]:
        insight = tile.get("insight") or {}
        if insight.get("id") == 16175646 and insight["columns"] == ["visitors", "pageviews"]:
            visitors, views = insight["result"][0]
            updated = datetime.fromisoformat(insight["last_refresh"])
            return {"visitors": count(visitors), "views": count(views), "updated": updated}
    raise ValueError("Missing audience insight")


def subscribers():
    url = settings.NEWSLETTER_LISTMONK_URL.rstrip("/")
    auth = (settings.NEWSLETTER_API_USER, settings.NEWSLETTER_API_TOKEN)
    if not (url and settings.NEWSLETTER_LIST_ID and all(auth)):
        return None
    response = requests.get(f"{url}/api/lists/{settings.NEWSLETTER_LIST_ID}", auth=auth, timeout=3)
    response.raise_for_status()
    return {"total": count(response.json()["data"]["subscriber_statuses"]["confirmed"]), "updated": timezone.now()}


def snapshot(name, fetch):
    key = f"sponsor:v1:{name}"
    previous = cache.get(key)
    if not cache.add(key + ":refresh", True, 60):
        return previous
    try:
        value = fetch()
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return previous
    if value is not None:
        cache.set(key, value, 86400)
        cache.set(key + ":refresh", True, 900)
    return value
