"""Symulacja awarii i opóźnień dla testów odporności klienta (mitmproxy 12).
Uzycie: mitmdump --mode reverse:https://127.0.0.1:PORT_CELU --ssl-insecure -s awarie.py
Sprawdzone 02.10.2026: /awaria -> 503 z Retry-After bez kontaktu z celem, /wolno -> +2 s.
"""
import asyncio
from mitmproxy import http

async def request(flow: http.HTTPFlow):
    if flow.request.path.startswith("/wolno"):
        await asyncio.sleep(2)                       # opóźnienie bez blokowania innych połączeń
    if flow.request.path.startswith("/awaria"):
        flow.response = http.Response.make(          # odpowiedź bez wysyłania żądania do celu
            503, b'{"blad":"symulowana awaria"}',
            {"Content-Type": "application/json", "Retry-After": "5"})
