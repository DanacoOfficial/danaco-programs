#!/usr/bin/env python3
# skill: ghost
# danaco-id: danaco-id-1081
# program: ghost
# plik: scripts/ghost-api.py
"""Obsługa Ghost 6 przez Admin API bez przeglądarki: założenie właściciela, publikacja wpisów, eksport treści, klucz Content API.
Użycie:
  ghost-api.py BAZA wlasciciel PLIK_HASLA                 zakłada właściciela (hasło losowe do pliku 0600), gdy instancja jest nowa
  ghost-api.py BAZA wpisy PLIK_HASLA wpisy.json           publikuje wpisy; wpisy.json: [{"title", "html", "tags", "custom_excerpt", "status"}]
  ghost-api.py BAZA eksport PLIK_HASLA wynik.json         zapisuje całą treść (wpisy, strony, tagi, ustawienia) jako JSON
  ghost-api.py BAZA klucz PLIK_HASLA PLIK_KLUCZA [NAZWA]  tworzy integrację i zapisuje klucz Content API do pliku 0600
BAZA to adres lokalny instancji (np. http://127.0.0.1:20951). Zmienne: GHOST_EMAIL (domyślnie redakcja@example.com),
GHOST_TYTUL (tytuł nowego bloga), GHOST_SCHEMAT (https, gdy adres publiczny instancji jest https: Ghost przekierowuje wtedy http na https).
Hasła i klucze trafiają wyłącznie do plików z prawami 0600, nigdy na ekran."""
import http.cookiejar
import json
import os
import secrets
import sys
import urllib.request


class Ghost:
    def __init__(self, baza):
        self.baza = baza.rstrip("/")
        self.api = self.baza + "/ghost/api/admin"
        self.sloik = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.sloik))
        self.naglowki = {
            "Content-Type": "application/json",
            "Origin": self.baza,
            "Accept-Version": "v6.0",
            "X-Forwarded-Proto": os.environ.get("GHOST_SCHEMAT", "http"),
        }

    def zadanie(self, metoda, sciezka, dane=None):
        zadanie = urllib.request.Request(
            self.api + sciezka, method=metoda, headers=self.naglowki,
            data=None if dane is None else json.dumps(dane).encode(),
        )
        with self.opener.open(zadanie) as odpowiedz:
            tresc = odpowiedz.read()
        try:
            return json.loads(tresc)
        except ValueError:
            return {}

    def zaloguj(self, haslo):
        self.zadanie("POST", "/session/", {"username": os.environ.get("GHOST_EMAIL", "redakcja@example.com"), "password": haslo})


def zapisz_sekret(sciezka, tresc):
    deskryptor = os.open(sciezka, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(deskryptor, "w") as plik:
        plik.write(tresc)


def haslo_z_pliku(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return plik.read().strip()


def wlasciciel(ghost, plik_hasla):
    if ghost.zadanie("GET", "/authentication/setup/")["setup"][0]["status"]:
        sys.exit("instancja jest już skonfigurowana; zaloguj się hasłem z istniejącego pliku")
    haslo = secrets.token_urlsafe(18)
    zapisz_sekret(plik_hasla, haslo)
    ghost.zadanie("POST", "/authentication/setup/", {"setup": [{
        "name": "Redakcja", "email": os.environ.get("GHOST_EMAIL", "redakcja@example.com"),
        "password": haslo, "blogTitle": os.environ.get("GHOST_TYTUL", "Blog"),
    }]})
    print(f"właściciel założony: {os.environ.get('GHOST_EMAIL', 'redakcja@example.com')} (hasło w {plik_hasla})")


def wpisy(ghost, plik_wpisow):
    with open(plik_wpisow, encoding="utf-8") as plik:
        lista = json.load(plik)
    for wpis in lista:
        wpis.setdefault("status", "published")
        opublikowany = ghost.zadanie("POST", "/posts/?source=html", {"posts": [wpis]})["posts"][0]
        print(opublikowany["status"], opublikowany["url"])


def eksport(ghost, wynik):
    baza = ghost.zadanie("GET", "/db/")["db"][0]
    with open(wynik, "w", encoding="utf-8") as plik:
        json.dump({"db": [baza]}, plik, ensure_ascii=False)
    dane = baza["data"]
    print(f"Ghost {baza['meta']['version']}: tabel {len(dane)}, wpisów {len(dane['posts'])}, tagów {len(dane['tags'])} -> {wynik}")


def klucz(ghost, plik_klucza, nazwa):
    integracja = ghost.zadanie("POST", "/integrations/", {"integrations": [{"name": nazwa}]})["integrations"][0]
    content = next(k for k in integracja["api_keys"] if k["type"] == "content")
    zapisz_sekret(plik_klucza, content["secret"])
    print(f"integracja {nazwa!r} utworzona, klucz Content API w {plik_klucza}")


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    baza, polecenie, plik_hasla = sys.argv[1:4]
    dodatkowy = sys.argv[4] if len(sys.argv) > 4 else None
    ghost = Ghost(baza)
    if polecenie == "wlasciciel":
        wlasciciel(ghost, plik_hasla)
        return
    ghost.zaloguj(haslo_z_pliku(plik_hasla))
    if polecenie == "wpisy" and dodatkowy:
        wpisy(ghost, dodatkowy)
    elif polecenie == "eksport" and dodatkowy:
        eksport(ghost, dodatkowy)
    elif polecenie == "klucz" and dodatkowy:
        klucz(ghost, dodatkowy, sys.argv[5] if len(sys.argv) > 5 else "Odczyt treści")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ghost` · danaco-id-1081 · plik `scripts/ghost-api.py`
