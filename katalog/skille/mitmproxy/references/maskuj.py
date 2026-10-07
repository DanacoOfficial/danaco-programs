"""Maskowanie sekretów w zapisanych przepływach: mitmdump -nr we.flow -s maskuj.py -w wy.flow
Sprawdzone 02.10.2026: Authorization i pole token_sesji zamaskowane (0 trafień w wy.flow)."""
import re
from mitmproxy import http

NAGLOWKI = ("authorization", "cookie", "set-cookie", "x-api-key")
POLA = re.compile(r'("(?:token\w*|access_token|refresh_token|haslo|password|secret\w*)"\s*:\s*)"[^"]*"', re.I)

def response(flow: http.HTTPFlow):
    for h in NAGLOWKI:
        if h in flow.request.headers:
            flow.request.headers[h] = "***"
        if flow.response and h in flow.response.headers:
            flow.response.headers[h] = "***"
    for wiadomosc in (flow.request, flow.response):
        if wiadomosc and "json" in wiadomosc.headers.get("content-type", ""):
            wiadomosc.text = POLA.sub(r'\1"***"', wiadomosc.text)
