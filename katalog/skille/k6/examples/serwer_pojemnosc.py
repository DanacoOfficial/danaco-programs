#!/usr/bin/env python3
"""Usługa testowa o ZNANEJ pojemności – do przykładów k6.

4 „pracowników” (semafor), każde żądanie /api/produkty zajmuje pracownika na PRACA_MS (domyślnie 20 ms)
→ teoretyczna przepustowość 4 / 0,020 s = 200 żądań/s. Powyżej tego kolejka rośnie, czasy też.
WERSJA=2 symuluje optymalizację (pamięć podręczna: 5 ms → ok. 800 żądań/s).
Uruchomienie: python3 serwer_pojemnosc.py PORT
"""
import json, os, sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PRACA_MS = float(os.environ.get("PRACA_MS", "5" if os.environ.get("WERSJA") == "2" else "20"))
PRACOWNICY = threading.Semaphore(int(os.environ.get("PRACOWNICY", "4")))
PRODUKTY = json.dumps([{"id": i, "nazwa": f"Produkt {i}", "cena": 10 + i} for i in range(20)]).encode()


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def odp(self, kod, tresc, typ="application/json"):
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(tresc)))
        self.end_headers()
        self.wfile.write(tresc)

    def do_GET(self):
        if self.path.startswith("/zdrowie"):
            return self.odp(200, b'{"status":"ok"}')
        if self.path.startswith("/api/produkty"):
            with PRACOWNICY:
                time.sleep(PRACA_MS / 1000)
            return self.odp(200, PRODUKTY)
        self.odp(404, b"{}")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        dane = json.loads(self.rfile.read(n) or b"{}")
        if self.path.startswith("/api/koszyk"):
            with PRACOWNICY:
                time.sleep(PRACA_MS * 2 / 1000)
            ok = bool(dane.get("id"))
            return self.odp(201 if ok else 422, json.dumps({"ok": ok}).encode())
        self.odp(404, b"{}")


ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer.request_queue_size = 1024
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 19020), H).serve_forever()
