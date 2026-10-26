# skill: opentelemetry-instrument
# danaco-id: danaco-id-0315
# program: opentelemetry-instrument
# plik: scripts/minimalna.py
async def app(scope, receive, send):
    assert scope["type"] == "http"
    naglowki = [(b"content-type", b"text/plain")]
    await send({"type": "http.response.start", "status": 200, "headers": naglowki})
    await send({"type": "http.response.body", "body": b"asgi-ok"})

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `opentelemetry-instrument` · danaco-id-0315 · plik `scripts/minimalna.py`
