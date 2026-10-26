#!/usr/bin/env python3
# skill: schemathesis
# danaco-id: danaco-id-1053
# program: schemathesis
# plik: scripts/serwer-testowy.py
"""Lokalne API testowe z celowymi błędami do prób schemathesis (tylko 127.0.0.1).

GET /openapi.json            opis OpenAPI 3.0
GET /dodaj/{a}/{b}           zwraca {"wynik": a+b}; dla a == 0 błąd 500 (nieopisany w specyfikacji)
GET /produkt/{id}            zwraca {"id": id, "cena": ...}; dla id > 1000 cena jest napisem
                             zamiast liczby (niezgodność odpowiedzi ze schematem)
Parametry spoza zakresu ze specyfikacji (a, b poza 0..100, id < 1) błędna wersja przyjmuje,
wersja --naprawiony odrzuca kodem 400. Inne metody niż GET dostają 405 z nagłówkiem Allow.
Użycie: serwer-testowy.py PORT [--naprawiony]
Po starcie zapisuje plik serwer.gotowy w katalogu bieżącym.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NAPRAWIONY = "--naprawiony" in sys.argv
SPEC = {
    "openapi": "3.0.3",
    "info": {"title": "API testowe", "version": "1.0"},
    "paths": {
        "/dodaj/{a}/{b}": {"get": {
            "parameters": [
                {"name": "a", "in": "path", "required": True, "schema": {"type": "integer", "minimum": 0, "maximum": 100}},
                {"name": "b", "in": "path", "required": True, "schema": {"type": "integer", "minimum": 0, "maximum": 100}}],
            "responses": {"200": {"description": "suma", "content": {"application/json": {"schema": {
                "type": "object", "required": ["wynik"], "properties": {"wynik": {"type": "integer"}}}}}},
                "400": {"description": "parametr poza zakresem"}}}},
        "/produkt/{id}": {"get": {
            "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer", "minimum": 1}}],
            "responses": {"200": {"description": "produkt", "content": {"application/json": {"schema": {
                "type": "object", "required": ["id", "cena"],
                "properties": {"id": {"type": "integer"}, "cena": {"type": "number"}}}}}},
                "400": {"description": "parametr poza zakresem"}}}},
    },
}


class Obsluga(BaseHTTPRequestHandler):
    def log_message(self, *argumenty):
        pass

    def wyslij(self, kod, tresc):
        dane = json.dumps(tresc).encode()
        self.send_response(kod)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(dane)))
        self.end_headers()
        self.wfile.write(dane)

    def do_GET(self):
        czesci = self.path.split("?")[0].strip("/").split("/")
        try:
            if czesci == ["openapi.json"]:
                return self.wyslij(200, SPEC)
            if len(czesci) == 3 and czesci[0] == "dodaj":
                a, b = int(czesci[1]), int(czesci[2])
                if NAPRAWIONY and not (0 <= a <= 100 and 0 <= b <= 100):
                    return self.wyslij(400, {"blad": "parametr poza zakresem"})
                if a == 0 and not NAPRAWIONY:
                    return self.wyslij(500, {"blad": "dzielenie przez zero"})
                return self.wyslij(200, {"wynik": a + b})
            if len(czesci) == 2 and czesci[0] == "produkt":
                ident = int(czesci[1])
                if NAPRAWIONY and ident < 1:
                    return self.wyslij(400, {"blad": "parametr poza zakresem"})
                cena = "12,50" if ident > 1000 and not NAPRAWIONY else 12.5
                return self.wyslij(200, {"id": ident, "cena": cena})
        except ValueError:
            return self.wyslij(400, {"blad": "zly parametr"})
        return self.wyslij(404, {"blad": "brak"})

    def metoda_niedozwolona(self):
        self.send_response(405)
        self.send_header("Allow", "GET")
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_TRACE = metoda_niedozwolona

    def send_error(self, code, message=None, explain=None):
        # Metody spoza listy (np. QUERY) http.server zgłasza jako 501; API ma odpowiadać 405.
        if code == 501:
            return self.metoda_niedozwolona()
        return super().send_error(code, message, explain)


def main():
    serwer = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Obsluga)
    open("serwer.gotowy", "w").close()
    serwer.serve_forever()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `schemathesis` · danaco-id-1053 · plik `scripts/serwer-testowy.py`
