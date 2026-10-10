#!/usr/bin/env python3
# skill: swaks
# danaco-id: danaco-id-1276
# program: swaks
# plik: scripts/odbierz-imap.py
# Czyta skrzynkę INBOX przez IMAP i wypisuje po jednym wierszu na wiadomość: temat, nadawca, typ, załączniki
# oraz wartości wskazanych nagłówków. Kod wyjścia 1, gdy liczba wiadomości różni się od --oczekuj.
# Użycie: odbierz-imap.py HOST PORT UŻYTKOWNIK HASŁO [--oczekuj N] [--naglowek NAZWA ...] [--czekaj SEKUNDY]
import argparse
import email
import email.header
import imaplib
import sys
import time


def zdekoduj(wartosc):
    return str(email.header.make_header(email.header.decode_header(wartosc or "")))


def odczytaj(argumenty):
    skrzynka = imaplib.IMAP4(argumenty.host, argumenty.port)
    skrzynka.login(argumenty.uzytkownik, argumenty.haslo)
    skrzynka.select("INBOX", readonly=True)
    koniec = time.time() + argumenty.czekaj
    while True:
        _, numery = skrzynka.search(None, "ALL")
        identyfikatory = numery[0].split()
        if len(identyfikatory) >= (argumenty.oczekuj or 1) or time.time() >= koniec:
            break
        time.sleep(0.5)
        skrzynka.noop()
    wiadomosci = []
    for numer in identyfikatory:
        _, dane = skrzynka.fetch(numer, "(RFC822)")
        wiadomosci.append(email.message_from_bytes(dane[0][1]))
    skrzynka.logout()
    return wiadomosci


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    parser.add_argument("uzytkownik")
    parser.add_argument("haslo")
    parser.add_argument("--oczekuj", type=int)
    parser.add_argument("--naglowek", action="append", default=[])
    parser.add_argument("--czekaj", type=float, default=0)
    argumenty = parser.parse_args()
    wiadomosci = odczytaj(argumenty)
    for wiadomosc in wiadomosci:
        zalaczniki = [czesc.get_filename() for czesc in wiadomosc.walk() if czesc.get_filename()]
        pola = [f"{n}={zdekoduj(wiadomosc[n])}" for n in argumenty.naglowek]
        print(" | ".join([f"temat={zdekoduj(wiadomosc['Subject'])}", f"od={zdekoduj(wiadomosc['From'])}",
                          f"typ={wiadomosc.get_content_type()}", f"zalaczniki={','.join(zalaczniki) or '-'}"] + pola))
    print(f"wiadomosci={len(wiadomosci)}")
    if argumenty.oczekuj is not None and len(wiadomosci) != argumenty.oczekuj:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `swaks` · danaco-id-1276 · plik `scripts/odbierz-imap.py`
