#!/usr/bin/env python3
"""Wzorcowy odbiornik webhookow Stripe (tylko biblioteka standardowa) - do testow i jako punkt odniesienia.

  STRIPE_WEBHOOK_SECRET=whsec_... python3 odbiornik_webhookow.py --port 18030 --baza zdarzenia.db

Robi to, co musi robic kazdy odbiornik produkcyjny:
1. weryfikuje podpis naglowka Stripe-Signature na SUROWEJ tresci zadania (HMAC-SHA256 z "t.tresc"),
   z tolerancja czasu (domyslnie 300 s) i porownaniem w czasie stalym;
2. jest idempotentny: zapisuje event.id i drugi raz tego samego zdarzenia nie przetwarza;
3. odpowiada 2xx szybko; praca wlasciwa (wysylka, faktura) idzie do kolejki/zadania w tle;
4. nie ufa kolejnosci zdarzen - stan obiektu bierze z tresci zdarzenia (albo pobiera z API).
"""
import argparse, hashlib, hmac, json, os, sqlite3, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOLERANCJA = 300


def sprawdz_podpis(tresc: bytes, naglowek: str, sekret: str, teraz=None, tolerancja=TOLERANCJA) -> bool:
    czesci = [p.split("=", 1) for p in naglowek.split(",") if "=" in p]
    t = next((v for k, v in czesci if k == "t"), None)
    podpisy = [v for k, v in czesci if k == "v1"]          # moze byc kilka (rotacja sekretu)
    if not t or not podpisy or not t.isdigit():
        return False
    if abs((teraz or time.time()) - int(t)) > tolerancja:   # ochrona przed powtorzeniem starego zadania
        return False
    oczekiwany = hmac.new(sekret.encode(), t.encode() + b"." + tresc, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(oczekiwany, p) for p in podpisy)


def podpisz(tresc: bytes, sekret: str, t=None) -> str:
    """Do testow: naglowek w formacie Stripe."""
    t = int(t or time.time())
    return f"t={t},v1=" + hmac.new(sekret.encode(), f"{t}.".encode() + tresc, hashlib.sha256).hexdigest()


class Odbiornik(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        tresc = self.rfile.read(int(self.headers.get("Content-Length", 0)))   # surowe bajty, bez json.loads przed weryfikacja
        if not sprawdz_podpis(tresc, self.headers.get("Stripe-Signature", ""), self.server.sekret):
            self.send_response(400); self.end_headers(); self.wfile.write(b"zly podpis"); return
        zd = json.loads(tresc)
        with self.server.blokada:
            nowe = self.server.db.execute("INSERT OR IGNORE INTO zdarzenia(id, typ, odebrano) VALUES (?,?,?)",
                                          (zd["id"], zd["type"], time.time())).rowcount == 1
            self.server.db.commit()
        if nowe:
            obsluz(zd)
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok" if nowe else b"duplikat")


def obsluz(zd):
    obiekt = zd["data"]["object"]
    if zd["type"] == "checkout.session.completed" and obiekt.get("payment_status") == "paid":
        print("REALIZUJ zamowienie", obiekt.get("client_reference_id"), obiekt.get("amount_total"), obiekt.get("currency"))
    elif zd["type"] == "checkout.session.async_payment_succeeded":
        print("REALIZUJ (platnosc odroczona)", obiekt.get("client_reference_id"))
    elif zd["type"] in ("checkout.session.async_payment_failed", "payment_intent.payment_failed"):
        print("POWIADOM o nieudanej platnosci", obiekt.get("id"))
    elif zd["type"] == "charge.refunded":
        print("ZWROT", obiekt.get("id"), obiekt.get("amount_refunded"))
    else:
        print("pominiete", zd["type"])


def main():
    import threading
    a = argparse.ArgumentParser()
    a.add_argument("--port", type=int, default=18030)
    a.add_argument("--baza", default="zdarzenia.db")
    o = a.parse_args()
    s = ThreadingHTTPServer(("127.0.0.1", o.port), Odbiornik)
    s.sekret = os.environ["STRIPE_WEBHOOK_SECRET"]
    s.db = sqlite3.connect(o.baza, check_same_thread=False)
    s.db.execute("CREATE TABLE IF NOT EXISTS zdarzenia (id TEXT PRIMARY KEY, typ TEXT, odebrano REAL)")
    s.blokada = threading.Lock()
    s.serve_forever()


if __name__ == "__main__":
    main()
