#!/usr/bin/env python3
# skill: zap
# danaco-id: danaco-id-0091
# program: zap
# plik: scripts/serwer-testowy.py
"""Lokalny cel skanu ZAP: dwie strony z odnośnikiem i formularzem na 127.0.0.1, wolny port.

Użycie: python3 serwer-testowy.py PLIK_PORTU [--naglowki]
Wypisuje port do PLIK_PORTU i obsługuje żądania do zabicia procesu. Z --naglowki wysyła komplet
nagłówków bezpieczeństwa i ukrywa wersję serwera, bez niego odpowiada jak goły serwer plików.
"""
import http.server
import sys

STRONY = {
    "/": b'<html><head><title>Sklep</title></head><body><a href="/kontakt">Kontakt</a>'
         b'<form action="/kontakt" method="get"><input name="q"><input type="submit"></form></body></html>',
    "/kontakt": b'<html><head><title>Kontakt</title></head><body><a href="/">Start</a></body></html>',
}
NAGLOWKI = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; form-action 'self'",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
}


class Obsluga(http.server.BaseHTTPRequestHandler):
    zabezpieczony = False

    def version_string(self):
        return "serwer" if self.zabezpieczony else "SimpleHTTP/0.6 Python/3.12"

    def do_GET(self):
        tresc = STRONY.get(self.path.split("?")[0])
        self.send_response(200 if tresc else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        if self.zabezpieczony:
            for nazwa, wartosc in NAGLOWKI.items():
                self.send_header(nazwa, wartosc)
        self.end_headers()
        self.wfile.write(tresc or b"brak")

    def log_message(self, *args):
        pass


def main():
    Obsluga.zabezpieczony = "--naglowki" in sys.argv[2:]
    serwer = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Obsluga)
    with open(sys.argv[1], "w") as plik:
        plik.write(str(serwer.server_address[1]))
    serwer.serve_forever()


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zap` · danaco-id-0091 · plik `scripts/serwer-testowy.py`
