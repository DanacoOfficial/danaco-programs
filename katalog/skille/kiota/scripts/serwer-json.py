#!/usr/bin/env python3
# skill: kiota
# danaco-id: danaco-id-0764
# program: kiota
# plik: scripts/serwer-json.py
"""Serwer próbny HTTP na 127.0.0.1: GET /<ścieżka> zwraca plik <katalog>/<ścieżka>.json jako application/json.

Użycie: python3 serwer-json.py KATALOG PORT [CZAS_S]
Kończy się sam po CZAS_S sekundach (domyślnie 60), żeby nie zostawał w tle po przepisie.
"""
import http.server
import pathlib
import sys
import threading


def main():
    katalog, port = pathlib.Path(sys.argv[1]).resolve(), int(sys.argv[2])
    czas = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0

    class Obsluga(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            plik = (katalog / (self.path.strip("/") + ".json")).resolve()
            if katalog not in plik.parents or not plik.is_file():
                self.send_error(404)
                return
            tresc = plik.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(tresc)))
            self.end_headers()
            self.wfile.write(tresc)

        def log_message(self, *argumenty):
            pass

    serwer = http.server.ThreadingHTTPServer(("127.0.0.1", port), Obsluga)
    threading.Timer(czas, serwer.shutdown).start()
    serwer.serve_forever()


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kiota` · danaco-id-0764 · plik `scripts/serwer-json.py`
