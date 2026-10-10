#!/usr/bin/env python3
# skill: lychee · danaco-id: danaco-id-1091 · program: lychee · plik: scripts/serwer-testowy.py
"""Serwer HTTP na 127.0.0.1 z typowymi odpowiedziami do prób lychee bez ruchu do cudzych domen.

Ścieżki: /ok (200 z kotwicą #cel), /przekierowanie (301 na /ok), /bot (403 dla klienta z 'lychee'
w User-Agent), /wolno (odpowiedź po 4 s), każda inna 404. Port wolny, zapisany do pliku z argumentu.
"""
import http.server
import sys
import time


class Obsluga(http.server.BaseHTTPRequestHandler):
    def log_message(self, *argumenty):
        pass

    def do_GET(self):
        sciezka = self.path
        if sciezka == "/ok":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b'<html><body><h1 id="cel">ok</h1></body></html>')
        elif sciezka == "/przekierowanie":
            self.send_response(301)
            self.send_header("Location", "/ok")
            self.end_headers()
        elif sciezka == "/bot":
            klient = self.headers.get("User-Agent", "").lower()
            self.send_response(403 if "lychee" in klient else 200)
            self.end_headers()
        elif sciezka == "/wolno":
            time.sleep(4)
            self.send_response(200)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    do_HEAD = do_GET


serwer = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Obsluga)
with open(sys.argv[1] if len(sys.argv) > 1 else "port.txt", "w", encoding="utf-8") as plik:
    plik.write(str(serwer.server_address[1]))
serwer.serve_forever()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
