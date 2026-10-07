# skill: curl
# danaco-id: danaco-id-0261
# program: curl
# plik: scripts/serwer-testowy.py
"""Lokalny serwer HTTP do ćwiczeń z curl: stałe odpowiedzi, przekierowania, błędy, echo, ciasteczka i opóźnienie.

Użycie: python3 serwer-testowy.py PORT [CZAS_ZYCIA_S]
Nasłuchuje wyłącznie na 127.0.0.1 i kończy pracę po CZAS_ZYCIA_S sekundach (domyślnie 120), żeby nie zostawać w tle.
Ścieżki: /liczby.txt (200, 3 wiersze), /json, /przekierowanie (302), /podwojne (dwa przekierowania), /blad (500),
/niestabilny (dwa razy 503, potem 200), /wolny (odpowiedź po 5 s), /naglowki (echo Authorization), /ciastko
(Set-Cookie), /pokaz (echo Cookie), /echo (POST lub PUT: echo typu i treści). Pozostałe ścieżki dają 404.
"""
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LICZBY = b"1\n2\n3\n"
DOKUMENT_JSON = json.dumps({"pole": {"podpole": "wartosc"}}).encode("utf-8")
NIESTABILNY = {"proby": 0}


class Obsluga(BaseHTTPRequestHandler):
    def log_message(self, format, *argumenty):
        return

    def wyslij(self, kod, tresc=b"", typ="text/plain; charset=utf-8", naglowki=()):
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(tresc)))
        for nazwa, wartosc in naglowki:
            self.send_header(nazwa, wartosc)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(tresc)

    def odczytaj_tresc(self):
        return self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8")

    def obsluz_pobranie(self):
        sciezka = self.path
        if sciezka == "/liczby.txt":
            self.wyslij(200, LICZBY)
        elif sciezka == "/json":
            self.wyslij(200, DOKUMENT_JSON, "application/json")
        elif sciezka == "/przekierowanie":
            self.wyslij(302, b"", naglowki=[("Location", "/liczby.txt")])
        elif sciezka == "/podwojne":
            self.wyslij(302, b"", naglowki=[("Location", "/przekierowanie")])
        elif sciezka == "/blad":
            self.wyslij(500, b"blad serwera\n")
        elif sciezka == "/niestabilny":
            NIESTABILNY["proby"] += 1
            if NIESTABILNY["proby"] <= 2:
                self.wyslij(503, b"chwilowo niedostepny\n", naglowki=[("Retry-After", "1")])
            else:
                self.wyslij(200, b"ok\n")
        elif sciezka == "/wolny":
            time.sleep(5)
            self.wyslij(200, b"po zwloce\n")
        elif sciezka == "/naglowki":
            self.wyslij(200, ("Authorization=" + (self.headers.get("Authorization") or "") + "\n").encode("utf-8"))
        elif sciezka == "/ciastko":
            self.wyslij(200, b"ustawiono\n", naglowki=[("Set-Cookie", "sesja=abc; Path=/")])
        elif sciezka == "/pokaz":
            self.wyslij(200, ("Cookie=" + (self.headers.get("Cookie") or "") + "\n").encode("utf-8"))
        else:
            self.wyslij(404, b"brak\n")

    def obsluz_zapis(self):
        tresc = self.odczytaj_tresc()
        if self.path == "/echo":
            typ = self.headers.get("Content-Type") or ""
            self.wyslij(200, f"typ={typ} tresc={tresc}\n".encode("utf-8"))
        else:
            self.wyslij(404, b"brak\n")

    do_GET = obsluz_pobranie
    do_HEAD = obsluz_pobranie
    do_POST = obsluz_zapis
    do_PUT = obsluz_zapis


if len(sys.argv) not in (2, 3):
    sys.exit(__doc__)
port = int(sys.argv[1])
czas_zycia = float(sys.argv[2]) if len(sys.argv) == 3 else 120.0

serwer = ThreadingHTTPServer(("127.0.0.1", port), Obsluga)
serwer.daemon_threads = True
threading.Timer(czas_zycia, serwer.shutdown).start()
serwer.serve_forever()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `curl` · danaco-id-0261 · plik `scripts/serwer-testowy.py`
