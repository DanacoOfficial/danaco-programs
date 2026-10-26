# skill: granian
# danaco-id: danaco-id-0273
# program: granian
# plik: assets/aplikacja.py
"""Minimalne aplikacje WSGI i ASGI do prób serwera bez frameworka."""
import os


def wsgi(environ, start_response):
    tresc = f"wsgi {environ['PATH_INFO']} pid={os.getpid()}".encode()
    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8"), ("Content-Length", str(len(tresc)))])
    return [tresc]


async def asgi(scope, receive, send):
    if scope["type"] != "http":
        return
    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"text/plain")]})
    await send({"type": "http.response.body", "body": f"asgi {scope['path']}".encode()})
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `granian` · danaco-id-0273 · plik `assets/aplikacja.py`
