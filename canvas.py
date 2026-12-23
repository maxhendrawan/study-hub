"""Minimal Canvas client. The hub sets BASE and TOKEN before using it. Read-only: it never submits or changes anything."""
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = TOKEN = ""


def _open(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
    return urllib.request.urlopen(req, timeout=60)


def get(path, **params):
    """GET all pages of an API endpoint (follows Link rel=next)."""
    url = f"{BASE}/api/v1/{path}?" + urllib.parse.urlencode({"per_page": 100, **params}, doseq=True)
    out = []
    while url:
        with _open(url) as r:
            data = json.load(r)
            nxt = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link", ""))
        if not isinstance(data, list):
            return data
        out += data
        url = nxt and nxt.group(1)
    return out


def text(h):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", h or "")).split())


def courses():
    return [c for c in get("courses", enrollment_state="active") if c.get("name")]


def files(cid, flt=""):
    try:
        fs = get(f"courses/{cid}/files")
    except urllib.error.HTTPError as e:
        if e.code not in (401, 403, 404):
            raise
        # Files tab hidden by instructor -> collect files linked from modules instead
        fs = [get(f"courses/{cid}/files/{i['content_id']}")
              for m in get(f"courses/{cid}/modules", **{"include[]": "items"})
              for i in m.get("items") or [] if i["type"] == "File"]
    return [f for f in fs if flt.lower() in f["display_name"].lower()]


def planner(days):
    now = datetime.now(timezone.utc)
    return get("planner/items", start_date=now.isoformat(), end_date=(now + timedelta(days=days)).isoformat())


def _due(i):
    p = i["plannable"]
    return p.get("due_at") or p.get("start_at") or i.get("plannable_date")


def _submitted(i):
    sub = i.get("submissions") or {}
    return isinstance(sub, dict) and sub.get("submitted")
