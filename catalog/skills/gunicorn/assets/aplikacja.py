# skill: gunicorn
# danaco-id: danaco-id-0274
# program: gunicorn
# plik: assets/aplikacja.py
"""Minimalne aplikacje WSGI i ASGI do prób serwera bez frameworka."""
import os
import time


def wsgi(environ, start_response):
    if environ["PATH_INFO"] == "/wolno":
        time.sleep(5)
    tresc = f"wsgi {environ['PATH_INFO']} pid={os.getpid()}".encode()
    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8"), ("Content-Length", str(len(tresc)))])
    return [tresc]


async def asgi(scope, receive, send):
    if scope["type"] != "http":
        return
    await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"text/plain")]})
    await send({"type": "http.response.body", "body": f"asgi {scope['path']}".encode()})
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gunicorn` · danaco-id-0274 · plik `assets/aplikacja.py`
