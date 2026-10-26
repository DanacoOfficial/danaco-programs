# skill: prism
# danaco-id: danaco-id-1047
# program: prism
# plik: assets/zle-api.py
# Lokalny „backend” niezgodny z assets/api.yaml: cena jako tekst. Tylko do prób proxy na 127.0.0.1.
# Użycie: python3 zle-api.py PORT
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Obsluga(BaseHTTPRequestHandler):
    def do_GET(self):
        tresc = json.dumps([{"id": 1, "nazwa": "Kubek", "cena": "39,99"}]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(tresc)))
        self.end_headers()
        self.wfile.write(tresc)

    def log_message(self, *args):
        pass


HTTPServer(("127.0.0.1", int(sys.argv[1])), Obsluga).serve_forever()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `prism` · danaco-id-1047 · plik `assets/zle-api.py`
