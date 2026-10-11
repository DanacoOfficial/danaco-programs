#!/usr/bin/env python3
# skill: zap
# danaco-id: danaco-id-0091
# program: zap
# plik: scripts/aplikacja-podatna.py
"""Aplikacja próbna z celowymi podatnościami do szkolenia ze skanowania ZAP; wyłącznie 127.0.0.1.

Użycie: python3 aplikacja-podatna.py PLIK_PORTU [--poprawiona]
Port wolny (system przydziela numer powyżej 32767) trafia do PLIK_PORTU. Bez --poprawiona aplikacja ma:
brak nagłówków bezpieczeństwa, formularz logowania bez tokenu CSRF i wersję w nagłówku Server, ciasteczko sesji bez HttpOnly i SameSite,
odbity XSS (/szukaj?q=), SQL injection (/panel/zamowienia?id= i /api/produkty?kategoria=), ujawnienie
komunikatu bazy w błędzie. Z --poprawiona te same ścieżki są naprawione (komplet nagłówków, token CSRF w formularzu, ciasteczko
HttpOnly i SameSite, escapowanie, zapytania parametryzowane, ogólny komunikat błędu).
Endpointy: / (strona i formularz), /logowanie (POST: uzytkownik=jan haslo=haslo123), /panel (po zalogowaniu),
/wyloguj, /openapi.json, /api/produkty, /api/zamowienia (nagłówek Authorization: Bearer token-api-jan),
/graphql (POST), /_trafienia (liczniki żądań na ścieżkę: dowód, że skaner dotarł do endpointu).
"""
import html
import http.server
import json
import re
import secrets
import sqlite3
import sys
import threading
import urllib.parse

TOKEN_API = "token-api-jan"
TOKEN_CSRF = secrets.token_hex(8)
SESJE = {}
TRAFIENIA = {}
BLOKADA = threading.Lock()
NAGLOWKI = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; form-action 'self'",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
    "Cache-Control": "no-store",
}
OPENAPI = {
    "openapi": "3.0.3",
    "info": {"title": "Sklep API", "version": "1.0"},
    "servers": [{"url": "ADRES_CELU"}],
    "components": {"securitySchemes": {"token": {"type": "http", "scheme": "bearer"}}},
    "paths": {
        "/api/produkty": {"get": {"parameters": [
            {"name": "kategoria", "in": "query", "schema": {"type": "string"}, "example": "ksiazki"}],
            "responses": {"200": {"description": "lista produktów"}}}},
        "/api/zamowienia": {"get": {"security": [{"token": []}], "parameters": [
            {"name": "id", "in": "query", "schema": {"type": "integer"}, "example": 1}],
            "responses": {"200": {"description": "zamówienie"}}}},
    },
}


def baza():
    polaczenie = sqlite3.connect(":memory:", check_same_thread=False)
    polaczenie.executescript(
        "create table produkty(id integer primary key, nazwa text, kategoria text);"
        "insert into produkty values (1,'Atlas ptaków','ksiazki'),(2,'Lampa biurkowa','dom'),(3,'Zeszyt A5','ksiazki');"
        "create table zamowienia(id integer primary key, klient text, kwota real);"
        "insert into zamowienia values (1,'jan',120.5),(2,'anna',89.0);"
    )
    return polaczenie


BAZA = baza()
BLOKADA_BAZY = threading.Lock()


def zapytanie(sql, parametry=()):
    with BLOKADA_BAZY:
        return BAZA.execute(sql, parametry).fetchall()


class Obsluga(http.server.BaseHTTPRequestHandler):
    poprawiona = False
    adres = ""

    def version_string(self):
        return "serwer" if self.poprawiona else "SimpleHTTP/0.6 Python/3.12"

    def log_message(self, *args):
        pass

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def odpowiedz(self, kod, tresc, typ="text/html; charset=utf-8", dodatkowe=()):
        dane = tresc if isinstance(tresc, bytes) else tresc.encode()
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(dane)))
        if self.poprawiona:
            for nazwa, wartosc in NAGLOWKI.items():
                self.send_header(nazwa, wartosc)
        for nazwa, wartosc in dodatkowe:
            self.send_header(nazwa, wartosc)
        self.end_headers()
        self.wfile.write(dane)

    def sesja(self):
        ciasteczka = self.headers.get("Cookie", "")
        trafienie = re.search(r"sesja=([0-9a-f]+)", ciasteczka)
        return SESJE.get(trafienie.group(1)) if trafienie else None

    def tekst(self, wartosc):
        return html.escape(wartosc) if self.poprawiona else wartosc

    def blad_bazy(self, wyjatek):
        komunikat = "Wystąpił błąd. Spróbuj ponownie." if self.poprawiona else "błąd bazy: %s" % wyjatek
        return self.odpowiedz(500, komunikat, "text/plain; charset=utf-8")

    def zlicz(self, sciezka):
        with BLOKADA:
            TRAFIENIA[sciezka] = TRAFIENIA.get(sciezka, 0) + 1

    def do_GET(self):
        adres = urllib.parse.urlsplit(self.path)
        sciezka, q = adres.path, urllib.parse.parse_qs(adres.query)
        self.zlicz(sciezka)
        pole = lambda nazwa, domyslnie="": q.get(nazwa, [domyslnie])[0]
        if sciezka == "/":
            self.odpowiedz(200, (
                '<html><head><title>Sklep</title></head><body><h1>Sklep</h1>'
                '<a href="/kontakt">Kontakt</a> <a href="/logowanie">Zaloguj</a>'
                '<form action="/szukaj" method="get"><input name="q"><input type="submit" value="Szukaj"></form>'
                '</body></html>'))
        elif sciezka == "/kontakt":
            self.odpowiedz(200, '<html><body><a href="/">Start</a></body></html>')
        elif sciezka == "/szukaj":
            self.odpowiedz(200, "<html><body><p>Wyniki dla: %s</p><a href=\"/\">Start</a></body></html>"
                           % self.tekst(pole("q")))
        elif sciezka == "/logowanie":
            self.odpowiedz(200, (
                '<html><body><form action="/logowanie" method="post">%s'
                '<input name="uzytkownik"><input name="haslo" type="password">'
                '<input type="submit" value="Zaloguj"></form></body></html>'
                % ('<input type="hidden" name="csrf_token" value="%s">' % TOKEN_CSRF if self.poprawiona else "")))
        elif sciezka == "/panel":
            uzytkownik = self.sesja()
            if not uzytkownik:
                return self.odpowiedz(302, "", dodatkowe=[("Location", "/logowanie")])
            self.odpowiedz(200, (
                '<html><body><p>Zalogowano jako %s</p><a href="/panel/zamowienia?id=1">Zamówienie 1</a> '
                '<a href="/wyloguj">Wyloguj</a></body></html>' % uzytkownik))
        elif sciezka == "/panel/zamowienia":
            if not self.sesja():
                return self.odpowiedz(302, "", dodatkowe=[("Location", "/logowanie")])
            try:
                if self.poprawiona:
                    wiersze = zapytanie("select klient, kwota from zamowienia where id = ?", (pole("id", "0"),))
                else:
                    wiersze = zapytanie("select klient, kwota from zamowienia where id = %s" % pole("id", "0"))
            except sqlite3.Error as wyjatek:
                return self.blad_bazy(wyjatek)
            self.odpowiedz(200, "<html><body><p>%s</p><a href=\"/panel\">Panel</a></body></html>" % wiersze)
        elif sciezka == "/wyloguj":
            self.odpowiedz(302, "", dodatkowe=[("Location", "/logowanie"), ("Set-Cookie", "sesja=; Max-Age=0")])
        elif sciezka == "/openapi.json":
            self.odpowiedz(200, json.dumps(OPENAPI).replace("ADRES_CELU", self.adres), "application/json")
        elif sciezka == "/api/produkty":
            try:
                if self.poprawiona:
                    wiersze = zapytanie("select id, nazwa from produkty where kategoria = ?", (pole("kategoria"),))
                else:
                    wiersze = zapytanie("select id, nazwa from produkty where kategoria = '%s'" % pole("kategoria"))
            except sqlite3.Error as wyjatek:
                return self.blad_bazy(wyjatek)
            self.odpowiedz(200, json.dumps([{"id": a, "nazwa": b} for a, b in wiersze]), "application/json")
        elif sciezka == "/api/zamowienia":
            if self.headers.get("Authorization") != "Bearer " + TOKEN_API:
                return self.odpowiedz(401, '{"blad":"brak uprawnień"}', "application/json")
            try:
                wiersze = zapytanie("select klient, kwota from zamowienia where id = ?", (pole("id", "0"),)) \
                    if self.poprawiona else zapytanie("select klient, kwota from zamowienia where id = %s" % pole("id", "0"))
            except sqlite3.Error as wyjatek:
                return self.blad_bazy(wyjatek)
            self.odpowiedz(200, json.dumps(wiersze), "application/json")
        elif sciezka == "/_trafienia":
            with BLOKADA:
                self.odpowiedz(200, json.dumps(TRAFIENIA), "application/json")
        else:
            self.odpowiedz(404, "brak", "text/plain; charset=utf-8")

    def do_POST(self):
        sciezka = urllib.parse.urlsplit(self.path).path
        self.zlicz(sciezka)
        dlugosc = int(self.headers.get("Content-Length", "0"))
        tresc = self.rfile.read(dlugosc).decode()
        if sciezka == "/logowanie":
            pola = urllib.parse.parse_qs(tresc)
            if self.poprawiona and pola.get("csrf_token") != [TOKEN_CSRF]:
                return self.odpowiedz(403, "Formularz wygasł. Odśwież stronę i spróbuj ponownie.")
            if pola.get("uzytkownik") == ["jan"] and pola.get("haslo") == ["haslo123"]:
                token = secrets.token_hex(16)
                SESJE[token] = "jan"
                flagi = "; Path=/; HttpOnly; SameSite=Strict" if self.poprawiona else "; Path=/"
                return self.odpowiedz(302, "", dodatkowe=[("Location", "/panel"), ("Set-Cookie", "sesja=" + token + flagi)])
            return self.odpowiedz(401, "<html><body>Błędne dane. <a href=\"/logowanie\">Zaloguj</a></body></html>")
        if sciezka == "/graphql":
            trafienie = re.search(r'produkty\(kategoria:\s*\\?"([^"\\]*)', tresc)
            if trafienie:
                try:
                    wiersze = zapytanie("select nazwa from produkty where kategoria = '%s'" % trafienie.group(1)) \
                        if not self.poprawiona else zapytanie("select nazwa from produkty where kategoria = ?", (trafienie.group(1),))
                except sqlite3.Error as wyjatek:
                    return self.blad_bazy(wyjatek)
                return self.odpowiedz(200, json.dumps({"data": {"produkty": [{"nazwa": r[0]} for r in wiersze]}}), "application/json")
            return self.odpowiedz(200, '{"data":null}', "application/json")
        self.odpowiedz(404, "brak", "text/plain; charset=utf-8")


def main():
    Obsluga.poprawiona = "--poprawiona" in sys.argv[2:]
    serwer = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Obsluga)
    Obsluga.adres = "http://127.0.0.1:%d" % serwer.server_address[1]
    with open(sys.argv[1], "w") as plik:
        plik.write(str(serwer.server_address[1]))
    serwer.serve_forever()


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zap` · danaco-id-0091 · plik `scripts/aplikacja-podatna.py`
