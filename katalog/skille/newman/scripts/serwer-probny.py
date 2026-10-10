#!/usr/bin/env python3
# skill: newman
# danaco-id: danaco-id-1040
# program: newman
# plik: scripts/serwer-probny.py
# Lokalne API próbne dla przepisów newmana: GET /api/produkty (20 pozycji), POST /api/koszyk (201, 422 przy ilosc > 5).
# Użycie: serwer-probny.py PORT   (zatrzymaj przez timeout albo trap)
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PRODUKTY = [{"id": i, "nazwa": f"Produkt {i}", "cena": 10.0 + i} for i in range(20)]


class Obsluga(BaseHTTPRequestHandler):
    def _odpowiedz(self, kod, tresc):
        dane = json.dumps(tresc).encode()
        self.send_response(kod)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(dane)))
        self.end_headers()
        self.wfile.write(dane)

    def do_GET(self):
        if self.path == "/api/produkty":
            self._odpowiedz(200, PRODUKTY)
        else:
            self._odpowiedz(404, {"blad": "brak zasobu"})

    def do_POST(self):
        dlugosc = int(self.headers.get("Content-Length", 0))
        try:
            wejscie = json.loads(self.rfile.read(dlugosc) or b"{}")
        except ValueError:
            self._odpowiedz(400, {"blad": "niepoprawny JSON"})
            return
        if self.path != "/api/koszyk":
            self._odpowiedz(404, {"blad": "brak zasobu"})
        elif wejscie.get("ilosc", 0) > 5:
            self._odpowiedz(422, {"blad": "ilosc ponad limit"})
        else:
            self._odpowiedz(201, {"id": wejscie.get("id"), "ilosc": wejscie.get("ilosc")})

    def log_message(self, *argumenty):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Obsluga).serve_forever()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `newman` · danaco-id-1040 · plik `scripts/serwer-probny.py`
