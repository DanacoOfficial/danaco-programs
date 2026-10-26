# skill: httpx
# danaco-id: danaco-id-0282
# program: httpx
# plik: scripts/serwer-proba.py
"""Lokalny serwer HTTP do prób klienta: echo żądania w JSON, przekierowanie, wybrany kod, opóźnienie.

Użycie: python3 serwer-proba.py PLIK_PORTU [SEKUNDY]. Ścieżki: /echo (dowolna metoda), /przekieruj,
/status/KOD, /wolno/SEKUNDY, /plik (tekst do pobrania). Port zapisuje do pliku; kończy się po czasie.
"""

import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


class Obsluga(BaseHTTPRequestHandler):
    def log_message(self, *argumenty):
        pass

    def wyslij(self, kod, tresc, typ="application/json", naglowki=None):
        dane = tresc.encode()
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(dane)))
        for nazwa, wartosc in (naglowki or {}).items():
            self.send_header(nazwa, wartosc)
        self.end_headers()
        try:
            self.wfile.write(dane)
        except (BrokenPipeError, ConnectionResetError):
            # Klient zrezygnował (np. próba --timeout); serwer prób nie ma komu odpowiadać.
            return

    def obsluz(self):
        adres = urlsplit(self.path)
        if adres.path == "/przekieruj":
            self.wyslij(302, "", "text/plain", {"Location": "/echo?z=przekierowania"})
        elif adres.path.startswith("/status/"):
            kod = int(adres.path.rsplit("/", 1)[1])
            self.wyslij(kod, json.dumps({"kod": kod}))
        elif adres.path.startswith("/wolno/"):
            time.sleep(float(adres.path.rsplit("/", 1)[1]))
            self.wyslij(200, json.dumps({"wolno": True}))
        elif adres.path == "/plik":
            self.wyslij(200, "Zażółć gęślą jaźń\n", "text/plain; charset=utf-8")
        else:
            dlugosc = int(self.headers.get("Content-Length") or 0)
            cialo = self.rfile.read(dlugosc).decode(errors="replace")
            echo = {
                "metoda": self.command,
                "sciezka": adres.path,
                "parametry": parse_qs(adres.query),
                "naglowki": {k.lower(): v for k, v in self.headers.items()},
                "cialo": cialo,
            }
            self.wyslij(200, json.dumps(echo, ensure_ascii=False))

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = obsluz


serwer = ThreadingHTTPServer(("127.0.0.1", 0), Obsluga)
with open(sys.argv[1], "w", encoding="utf-8") as plik:
    plik.write(str(serwer.server_address[1]))
threading.Timer(float(sys.argv[2]) if len(sys.argv) > 2 else 60, serwer.shutdown).start()
serwer.serve_forever()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `httpx` · danaco-id-0282 · plik `scripts/serwer-proba.py`
