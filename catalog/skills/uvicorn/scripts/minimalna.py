# skill: uvicorn
# danaco-id: danaco-id-0359
# program: uvicorn
# plik: scripts/minimalna.py
async def app(scope, receive, send):
    assert scope["type"] == "http"
    naglowki = [(b"content-type", b"text/plain")]
    await send({"type": "http.response.start", "status": 200, "headers": naglowki})
    await send({"type": "http.response.body", "body": b"asgi-ok"})

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `uvicorn` · danaco-id-0359 · plik `scripts/minimalna.py`
