#!/usr/bin/env python3
# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: scripts/serwer-api.py
"""Minimalne REST API (tylko biblioteka standardowa) do przykładów hurl.

Uruchomienie: python3 serwer-api.py PORT   (nasłuch 127.0.0.1)
Endpointy: POST /api/logowanie, GET /api/profil, CRUD /api/klienci, GET /api/klienci?strona=&rozmiar=,
POST /api/zalaczniki (multipart), GET /zdrowie, GET /stara-sciezka (301).
Usterki do pokazania, że testy je łapią: BLAD_ROZMIAR=1, BLAD_UPLOAD=1 (zmienne środowiska).
"""
import json, re, sys, uuid, hashlib, os
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import datetime, timezone

UZYTKOWNICY = {"jan@example.pl": "Tajne-Haslo-1"}
TOKENY = {}
KLIENCI = {}
BLAD_ROZMIAR = os.environ.get("BLAD_ROZMIAR") == "1"   # usterka: rozmiar strony ignorowany
BLAD_UPLOAD = os.environ.get("BLAD_UPLOAD") == "1"     # usterka: obcinanie końcowego \n pliku
NIP = re.compile(r"^\d{10}$")


def teraz():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class H(BaseHTTPRequestHandler):
    server_version = "ApiDanaco/1.0"

    def log_message(self, *a):  # cisza w konsoli
        pass

    def wyslij(self, kod, dane=None, naglowki=None, typ="application/json"):
        tresc = b"" if dane is None else json.dumps(dane, ensure_ascii=False).encode()
        self.send_response(kod)
        if dane is not None:
            self.send_header("Content-Type", f"{typ}; charset=utf-8")
        self.send_header("Content-Length", str(len(tresc)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for k, v in (naglowki or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(tresc)

    def problem(self, kod, tytul, bledy=None):
        d = {"type": "about:blank", "title": tytul, "status": kod}
        if bledy:
            d["errors"] = bledy
        self.wyslij(kod, d, typ="application/problem+json")

    def cialo(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        return raw

    def json_ciala(self):
        try:
            return json.loads(self.cialo() or b"{}")
        except json.JSONDecodeError:
            return None

    def zalogowany(self):
        a = self.headers.get("Authorization", "")
        return TOKENY.get(a[7:]) if a.startswith("Bearer ") else None

    def walidacja(self, d):
        bledy = {}
        if not isinstance(d.get("nazwa"), str) or not d["nazwa"].strip():
            bledy["nazwa"] = "wymagana"
        if "nip" in d and not NIP.match(str(d["nip"])):
            bledy["nip"] = "10 cyfr"
        if not re.match(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", str(d.get("email", "")), re.I):
            bledy["email"] = "niepoprawny"
        return bledy

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/zdrowie":
            return self.wyslij(200, {"status": "ok"})
        if u.path == "/api/eksport/status":       # zadanie asynchroniczne: gotowe po 3. odpytaniu
            H.odpytania = getattr(H, "odpytania", 0) + 1
            return self.wyslij(200, {"stan": "gotowy" if H.odpytania >= 3 else "w_toku", "odpytanie": H.odpytania})
        if u.path == "/stara-sciezka":
            return self.wyslij(301, None, {"Location": "/zdrowie"})
        if u.path == "/api/profil":
            kto = self.zalogowany()
            return self.wyslij(200, {"email": kto}) if kto else self.problem(401, "Brak lub zły token")
        if u.path == "/api/klienci":
            if not self.zalogowany():
                return self.problem(401, "Brak lub zły token")
            q = parse_qs(u.query)
            strona = int(q.get("strona", ["1"])[0]); rozmiar = int(q.get("rozmiar", ["10"])[0])
            if BLAD_ROZMIAR:
                rozmiar = 10
            wszystkie = sorted(KLIENCI.values(), key=lambda k: k["id"])
            fragment = wszystkie[(strona - 1) * rozmiar: strona * rozmiar]
            return self.wyslij(200, {"dane": fragment, "strona": strona, "rozmiar": rozmiar,
                                     "razem": len(wszystkie)})
        m = re.fullmatch(r"/api/klienci/([0-9a-f]{8})", u.path)
        if m:
            if not self.zalogowany():
                return self.problem(401, "Brak lub zły token")
            k = KLIENCI.get(m.group(1))
            if not k:
                return self.problem(404, "Nie ma klienta")
            etag = '"' + hashlib.sha256(json.dumps(k, sort_keys=True).encode()).hexdigest()[:16] + '"'
            if self.headers.get("If-None-Match") == etag:
                return self.wyslij(304, None, {"ETag": etag})
            return self.wyslij(200, k, {"ETag": etag})
        self.problem(404, "Nie znaleziono")

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/api/logowanie":
            d = self.json_ciala() or {}
            if UZYTKOWNICY.get(d.get("email")) == d.get("haslo"):
                t = uuid.uuid4().hex
                TOKENY[t] = d["email"]
                return self.wyslij(200, {"token": t, "wygasa_za": 3600})
            return self.problem(401, "Zły e-mail lub hasło")
        if not self.zalogowany():
            return self.problem(401, "Brak lub zły token")
        if u.path == "/api/klienci":
            d = self.json_ciala()
            if d is None:
                return self.problem(400, "Niepoprawny JSON")
            bledy = self.walidacja(d)
            if bledy:
                return self.problem(422, "Błędy walidacji", bledy)
            kid = uuid.uuid4().hex[:8]
            k = {"id": kid, "nazwa": d["nazwa"].strip(), "email": d["email"], "nip": d.get("nip"),
                 "utworzono": teraz()}
            KLIENCI[kid] = k
            return self.wyslij(201, k, {"Location": f"/api/klienci/{kid}"})
        if u.path == "/api/zalaczniki":
            typ = self.headers.get("Content-Type", "")
            raw = self.cialo()
            if not typ.startswith("multipart/form-data"):
                return self.problem(415, "Wymagany multipart/form-data")
            granica = typ.split("boundary=")[1].encode()
            czesci = [c for c in raw.split(b"--" + granica) if b"filename=" in c]
            if not czesci:
                return self.problem(422, "Brak pliku")
            naglowek, _, tresc = czesci[0].partition(b"\r\n\r\n")
            tresc = tresc.rstrip(b"\r\n") if BLAD_UPLOAD else tresc[:-2]   # tylko CRLF przed granicą
            nazwa = re.search(rb'filename="([^"]+)"', naglowek).group(1).decode()
            return self.wyslij(201, {"plik": nazwa, "bajty": len(tresc),
                                     "sha256": hashlib.sha256(tresc).hexdigest()})
        self.problem(404, "Nie znaleziono")

    def do_PUT(self):
        if not self.zalogowany():
            return self.problem(401, "Brak lub zły token")
        m = re.fullmatch(r"/api/klienci/([0-9a-f]{8})", urlparse(self.path).path)
        if not m or m.group(1) not in KLIENCI:
            return self.problem(404, "Nie ma klienta")
        d = self.json_ciala() or {}
        bledy = self.walidacja(d)
        if bledy:
            return self.problem(422, "Błędy walidacji", bledy)
        KLIENCI[m.group(1)].update({"nazwa": d["nazwa"], "email": d["email"], "nip": d.get("nip")})
        self.wyslij(200, KLIENCI[m.group(1)])

    def do_DELETE(self):
        if not self.zalogowany():
            return self.problem(401, "Brak lub zły token")
        m = re.fullmatch(r"/api/klienci/([0-9a-f]{8})", urlparse(self.path).path)
        if not m or m.group(1) not in KLIENCI:
            return self.problem(404, "Nie ma klienta")
        del KLIENCI[m.group(1)]
        self.wyslij(204)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 19010
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `scripts/serwer-api.py`
