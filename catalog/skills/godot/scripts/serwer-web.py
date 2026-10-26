#!/usr/bin/env python3
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/serwer-web.py
"""Serwer statyczny dla eksportu Godot Web: nagłówki COOP i COEP oraz poprawne typy MIME.

Użycie: serwer-web.py KATALOG [PORT]   (domyślnie 8080, nasłuch tylko na 127.0.0.1)
Nagłówki są potrzebne wariantowi z wątkami (SharedArrayBuffer); wariant bez wątków działa też bez nich.
"""
import functools
import http.server
import sys


class Obsluga(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".js": "text/javascript",
        ".pck": "application/octet-stream",
    }

    def end_headers(self) -> None:
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("użycie: serwer-web.py KATALOG [PORT]")
    katalog = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
    uchwyt = functools.partial(Obsluga, directory=katalog)
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), uchwyt) as serwer:
        serwer.serve_forever()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/serwer-web.py`
