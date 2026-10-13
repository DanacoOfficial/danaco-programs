# skill: penpot-mcp | danaco-id: danaco-id-0589 | program: penpot-mcp | plik: scripts/serwer-wtyczki.py
"""Serwer plików wtyczki Penpot MCP z nagłówkami CORS dla przeglądarki z Penpotem.

Użycie: serwer-wtyczki.py KATALOG_DIST [--host 127.0.0.1] [--port 4400]
Penpot wczytuje manifest wtyczki z http://localhost:4400/manifest.json, więc port domyślny musi zostać 4400.
"""
import argparse
import functools
import http.server


class ObslugaCors(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()


def main():
    parser = argparse.ArgumentParser(description="Serwer plików wtyczki Penpot MCP z nagłówkami CORS")
    parser.add_argument("katalog", help="katalog dist wtyczki")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4400)
    args = parser.parse_args()
    obsluga = functools.partial(ObslugaCors, directory=args.katalog)
    http.server.ThreadingHTTPServer((args.host, args.port), obsluga).serve_forever()


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
