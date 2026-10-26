# skill: mitmproxy · danaco-id: danaco-id-0072 · program: mitmproxy · plik: scripts/maskuj.py
import re

from mitmproxy import http

NAGLOWKI = ("authorization", "proxy-authorization", "cookie", "set-cookie", "x-api-key")
PARAMETRY_ADRESU = ("token", "access_token", "api_key", "apikey", "password", "haslo")
POLA_JSON = re.compile(
    r'("(?:token\w*|access_token|refresh_token|haslo|password|secret\w*)"\s*:\s*)"[^"]*"',
    re.I,
)
MASKA = "***"


def zamaskuj_naglowki(wiadomosc):
    for naglowek in NAGLOWKI:
        if naglowek in wiadomosc.headers:
            wiadomosc.headers[naglowek] = MASKA


def zamaskuj_json(wiadomosc):
    if "json" in wiadomosc.headers.get("content-type", ""):
        wiadomosc.text = POLA_JSON.sub(r'\1"' + MASKA + '"', wiadomosc.text)


def response(flow: http.HTTPFlow):
    for parametr in PARAMETRY_ADRESU:
        if parametr in flow.request.query:
            flow.request.query[parametr] = MASKA
    zamaskuj_naglowki(flow.request)
    zamaskuj_json(flow.request)
    if flow.response:
        zamaskuj_naglowki(flow.response)
        zamaskuj_json(flow.response)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmproxy` · danaco-id-0072 · plik `scripts/maskuj.py`
