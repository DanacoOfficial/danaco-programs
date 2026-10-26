#!/usr/bin/env python3
# skill: stripe · danaco-id: danaco-id-1109 · program: stripe · plik: scripts/stripe-odbiornik.py
"""Wzorcowy odbiornik webhooków Stripe (biblioteka standardowa) i podpisywanie treści do testów.

serwer: STRIPE_WEBHOOK_SECRET=whsec_… stripe-odbiornik.py serwer --port 18030 --baza zdarzenia.db
podpis: STRIPE_WEBHOOK_SECRET=whsec_… stripe-odbiornik.py podpisz zdarzenie.json [--czas UNIX]
"""
import argparse
import hashlib
import hmac
import json
import os
import sqlite3
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOLERANCJA_S = 300


def sprawdz_podpis(tresc, naglowek, sekret, teraz=None):
    czesci = [p.split("=", 1) for p in naglowek.split(",") if "=" in p]
    t = next((v for k, v in czesci if k == "t"), "")
    podpisy = [v for k, v in czesci if k == "v1"]
    if not t.isdigit() or not podpisy:
        return False
    if abs((teraz or time.time()) - int(t)) > TOLERANCJA_S:
        return False
    oczekiwany = hmac.new(sekret.encode(), t.encode() + b"." + tresc, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(oczekiwany, p) for p in podpisy)


def podpisz(tresc, sekret, t=None):
    t = int(t or time.time())
    return f"t={t},v1=" + hmac.new(sekret.encode(), f"{t}.".encode() + tresc, hashlib.sha256).hexdigest()


def obsluz(zdarzenie):
    obiekt = zdarzenie["data"]["object"]
    typ = zdarzenie["type"]
    if typ == "checkout.session.completed" and obiekt.get("payment_status") == "paid":
        return f"REALIZUJ zamówienie {obiekt.get('client_reference_id')} {obiekt.get('amount_total')} {obiekt.get('currency')}"
    if typ == "checkout.session.async_payment_succeeded":
        return f"REALIZUJ (płatność odroczona) {obiekt.get('client_reference_id')}"
    if typ in ("checkout.session.async_payment_failed", "payment_intent.payment_failed"):
        return f"POWIADOM o nieudanej płatności {obiekt.get('id')}"
    if typ == "charge.refunded":
        return f"ZWROT {obiekt.get('id')} {obiekt.get('amount_refunded')}"
    return f"pominięte {typ}"


class Odbiornik(BaseHTTPRequestHandler):
    def log_message(self, *argumenty):
        return

    def odpowiedz(self, kod, tekst):
        self.send_response(kod)
        self.end_headers()
        self.wfile.write(tekst.encode())

    def do_POST(self):
        tresc = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if not sprawdz_podpis(tresc, self.headers.get("Stripe-Signature", ""), self.server.sekret):
            self.odpowiedz(400, "zły podpis")
            return
        zdarzenie = json.loads(tresc)
        with self.server.blokada:
            nowe = self.server.baza.execute(
                "INSERT OR IGNORE INTO zdarzenia(id, typ, odebrano) VALUES (?, ?, ?)",
                (zdarzenie["id"], zdarzenie["type"], time.time())).rowcount == 1
            self.server.baza.commit()
        if nowe:
            print(obsluz(zdarzenie), flush=True)
        self.odpowiedz(200, "ok" if nowe else "duplikat")


def main():
    p = argparse.ArgumentParser(description="Odbiornik webhooków Stripe i podpis testowy")
    pod = p.add_subparsers(dest="tryb", required=True)
    s = pod.add_parser("serwer")
    s.add_argument("--port", type=int, default=18030)
    s.add_argument("--baza", default="zdarzenia.db")
    g = pod.add_parser("podpisz")
    g.add_argument("plik")
    g.add_argument("--czas", type=int)
    a = p.parse_args()
    sekret = os.environ.get("STRIPE_WEBHOOK_SECRET")
    if not sekret:
        sys.exit("brak zmiennej STRIPE_WEBHOOK_SECRET")
    if a.tryb == "podpisz":
        with open(a.plik, "rb") as f:
            print(podpisz(f.read(), sekret, a.czas))
        return
    serwer = ThreadingHTTPServer(("127.0.0.1", a.port), Odbiornik)
    serwer.sekret = sekret
    serwer.baza = sqlite3.connect(a.baza, check_same_thread=False)
    serwer.baza.execute("CREATE TABLE IF NOT EXISTS zdarzenia (id TEXT PRIMARY KEY, typ TEXT, odebrano REAL)")
    serwer.blokada = threading.Lock()
    serwer.serve_forever()


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
