#!/usr/bin/env python3
# skill: nuclei
# danaco-id: danaco-id-0076
# program: nuclei
# plik: scripts/cel-probny.py
#
# Lokalny cel prób szablonów na 127.0.0.1; numer portu wybiera system i trafia do PLIK_PORTU.
# Tryby: klasyczny, spa (kod 200 dla każdej ścieżki), czysty (kod 404 wszędzie).
# Użycie: cel-probny.py TRYB PLIK_PORTU

import http.server
import sys
from pathlib import Path

ZAWARTOSC_ENV = b"DB_PASSWORD=sekret123\nAPP_KEY=abc\n"
ZAWARTOSC_ENV_SPA = b"APP_KEY=base64:abc\nDB_PASSWORD=x\n"
STRONA_KLASYCZNA = b"<html><body>Strona probna</body></html>"
STRONA_SPA = (
    b'<!doctype html><html><head><title>Sklep</title></head>'
    b'<body><div id="app"></div></body></html>'
)
KONFIGURACJA_JSON = b'{"debug": true, "version": "1.3.0-dev"}'
KONFIGURACJA_GIT = (
    b"[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n"
    b'[remote "origin"]\n\turl = https://git.example.invalid/nexus/app.git\n'
)


class ObslugaKlasyczna(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Server", "NexusTestApp/1.3.0-dev")
            self.send_header("X-Powered-By", "NexusFramework")
            self.end_headers()
            self.wfile.write(STRONA_KLASYCZNA)
        elif self.path == "/.env":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(ZAWARTOSC_ENV)
        elif self.path == "/admin/config.json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(KONFIGURACJA_JSON)
        elif self.path == "/.git/config":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(KONFIGURACJA_GIT)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *argumenty):
        pass


class ObslugaSpa(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/.env-prawdziwy":
            tresc, typ = ZAWARTOSC_ENV_SPA, "text/plain"
        else:
            tresc, typ = STRONA_SPA, "text/html"
        self.send_response(200)
        self.send_header("Content-Type", typ)
        self.send_header("Server", "nginx/1.18.0")
        self.send_header("X-Powered-By", "PHP/7.4.3")
        self.end_headers()
        self.wfile.write(tresc)

    def log_message(self, format, *argumenty):
        pass


class ObslugaCzysta(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *argumenty):
        pass


OBSLUGA = {
    "klasyczny": ObslugaKlasyczna,
    "spa": ObslugaSpa,
    "czysty": ObslugaCzysta,
}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in OBSLUGA:
        sys.exit("Użycie: cel-probny.py {klasyczny|spa|czysty} PLIK_PORTU")
    serwer = http.server.ThreadingHTTPServer(("127.0.0.1", 0), OBSLUGA[sys.argv[1]])
    Path(sys.argv[2]).write_text(str(serwer.server_address[1]))
    serwer.serve_forever()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nuclei` · danaco-id-0076 · plik `scripts/cel-probny.py`
