"""Offline provider responses for acceptance tests; never uses a live account."""
import json
from pathlib import Path

import httpx

from app.provider import ChessCom

FIXTURES = Path(__file__).parent / "fixtures"


def fixture_provider():
    calls = []

    def handle(request):
        calls.append(request)
        username = request.url.path.split("/")[3]
        if "/missing" in request.url.path:
            return httpx.Response(404)
        if "/limited" in request.url.path:
            return httpx.Response(429, headers={"Retry-After": "0"})
        if request.url.path.endswith("/games/archives"):
            name = "repertoire-archives.json" if username == "repertoire" else "archives.json"
            return httpx.Response(200, json=json.loads((FIXTURES / name).read_text()), headers={"ETag": '"archives-v1"', "Cache-Control": "max-age=0"})
        if request.url.path.endswith("/2026/11"):
            if request.headers.get("if-none-match") == '"november-v1"':
                return httpx.Response(304, headers={"ETag": '"november-v1"', "Cache-Control": "max-age=0"})
            name = "repertoire-november.json" if username == "repertoire" else "november.json"
            return httpx.Response(200, json=json.loads((FIXTURES / name).read_text()), headers={"ETag": '"november-v1"', "Last-Modified": "Mon, 30 Nov 2026 10:00:00 GMT", "Cache-Control": "max-age=0"})
        return httpx.Response(200, json={"username": username, "player_id": 1})

    return ChessCom(httpx.Client(transport=httpx.MockTransport(handle))), calls
