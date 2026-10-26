#!/usr/bin/env python3
# skill: swaks
# danaco-id: danaco-id-1276
# program: swaks
# plik: scripts/serwer-smtp-probny.py
# Lokalny serwer SMTP do prób swaksa: STARTTLS, TLS od połączenia, AUTH PLAIN i LOGIN, dostarczanie do Maildir
# i zestaw odrzuceń wywoływanych nazwą adresata lub nadawcy. Nic nie opuszcza 127.0.0.1.
# Użycie: serwer-smtp-probny.py KATALOG PORT [--port-tls PORT] [--certyfikat C --klucz K] [--wymagaj-tls-do-auth]
#         [--wymagaj-auth] [--limit-rozmiaru BAJTY]   (zatrzymanie: kill $(cat KATALOG/smtp.pid))
import argparse
import base64
import os
import re
import signal
import socket
import ssl
import sys
import threading
import time

HASLO = "tajne"
UZYTKOWNICY = {"u1", "u2", "u3", "jan", "anna"}
DOMENY = {"example.test", "localhost"}
ODRZUCENIA_ADRESATA = {
    "nieznany": "550 5.1.1 Użytkownik nieznany",
    "pelna": "452 4.2.2 Skrzynka przepełniona",
    "szara": "451 4.7.1 Greylisting, spróbuj później",
    "zablokowany": "554 5.7.1 Adresat zablokowany polityką",
}
NADAWCY_ODRZUCANI = {"spamer": "553 5.7.1 Nadawca odrzucony polityką"}
ZNACZNIK_TRESCI = b"XSPAM"
LICZNIK = iter(range(1, 10**9))
BLOKADA_LICZNIKA = threading.Lock()


class Konfiguracja:
    def __init__(self, argumenty):
        self.katalog = os.path.abspath(argumenty.katalog)
        self.kontekst_tls = None
        if argumenty.certyfikat:
            self.kontekst_tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            self.kontekst_tls.load_cert_chain(argumenty.certyfikat, argumenty.klucz)
        self.wymagaj_tls_do_auth = argumenty.wymagaj_tls_do_auth
        self.wymagaj_auth = argumenty.wymagaj_auth
        self.limit = argumenty.limit_rozmiaru
        self.dziennik = open(os.path.join(self.katalog, "smtp.log"), "a", buffering=1, encoding="utf-8")
        self.blokada_dziennika = threading.Lock()

    def zapisz(self, tekst):
        with self.blokada_dziennika:
            self.dziennik.write(f"{time.strftime('%H:%M:%S')} {tekst}\n")


def dostarcz(konfiguracja, uzytkownik, tresc):
    maildir = os.path.join(konfiguracja.katalog, "poczta", uzytkownik, "Maildir")
    for podkatalog in ("tmp", "new", "cur"):
        os.makedirs(os.path.join(maildir, podkatalog), exist_ok=True)
    with BLOKADA_LICZNIKA:
        numer = next(LICZNIK)
    nazwa = f"{int(time.time())}.M{numer}P{os.getpid()}.smtp-probny"
    sciezka_tmp = os.path.join(maildir, "tmp", nazwa)
    with open(sciezka_tmp, "wb") as plik:
        plik.write(tresc)
    os.rename(sciezka_tmp, os.path.join(maildir, "new", nazwa))
    return nazwa


class Sesja:
    def __init__(self, gniazdo, adres, konfiguracja, tls_od_poczatku):
        self.gniazdo = gniazdo
        self.adres = adres
        self.k = konfiguracja
        self.tls = tls_od_poczatku
        self.bufor = b""
        self.uwierzytelniony = None
        self.zresetuj()

    def zresetuj(self):
        self.nadawca = None
        self.adresaci = []

    def wyslij(self, *wiersze):
        dane = "".join(f"{w}\r\n" for w in wiersze).encode("utf-8")
        self.gniazdo.sendall(dane)
        for w in wiersze:
            self.k.zapisz(f"{self.adres[1]} > {w}")

    def wiersz(self):
        while b"\r\n" not in self.bufor:
            fragment = self.gniazdo.recv(65536)
            if not fragment:
                raise ConnectionError("rozłączono")
            self.bufor += fragment
        linia, self.bufor = self.bufor.split(b"\r\n", 1)
        return linia

    def tresc_data(self):
        czesci = []
        rozmiar = 0
        while True:
            linia = self.wiersz()
            if linia == b".":
                break
            if linia.startswith(b".."):
                linia = linia[1:]
            rozmiar += len(linia) + 2
            if rozmiar <= self.k.limit + 4096:
                czesci.append(linia)
        return b"\r\n".join(czesci) + b"\r\n", rozmiar

    def odpowiedz_ehlo(self):
        wiersze = ["250-localhost", f"250-SIZE {self.k.limit}", "250-PIPELINING", "250-8BITMIME",
                   "250-ENHANCEDSTATUSCODES"]
        if not self.tls and self.k.kontekst_tls:
            wiersze.append("250-STARTTLS")
        if self.tls or not self.k.wymagaj_tls_do_auth:
            wiersze.append("250-AUTH PLAIN LOGIN")
        wiersze.append("250 SMTPUTF8")
        self.wyslij(*wiersze)

    def uwierzytelnij(self, argument):
        if self.k.wymagaj_tls_do_auth and not self.tls:
            return self.wyslij("530 5.7.0 Najpierw wydaj STARTTLS")
        czesci = argument.split(None, 1)
        mechanizm = czesci[0].upper() if czesci else ""
        if mechanizm == "PLAIN":
            ladunek = czesci[1] if len(czesci) > 1 else self.pytanie("334 ")
            pola = base64.b64decode(ladunek).split(b"\0")
            login, haslo = (pola[-2], pola[-1]) if len(pola) >= 3 else (b"", b"")
        elif mechanizm == "LOGIN":
            login = base64.b64decode(czesci[1]) if len(czesci) > 1 else base64.b64decode(self.pytanie("334 VXNlcm5hbWU6"))
            haslo = base64.b64decode(self.pytanie("334 UGFzc3dvcmQ6"))
        else:
            return self.wyslij("504 5.5.4 Nieobsługiwany mechanizm")
        if login.decode("utf-8", "replace") in UZYTKOWNICY and haslo.decode("utf-8", "replace") == HASLO:
            self.uwierzytelniony = login.decode()
            self.wyslij("235 2.7.0 Uwierzytelniono")
        else:
            self.wyslij("535 5.7.8 Błędne dane logowania")

    def pytanie(self, odpowiedz):
        self.wyslij(odpowiedz)
        return self.wiersz().decode()

    def mail(self, argument):
        if self.k.wymagaj_auth and not self.uwierzytelniony:
            return self.wyslij("530 5.7.0 Wymagane uwierzytelnienie")
        trafienie = re.match(r"FROM:\s*<([^>]*)>(.*)$", argument, re.I)
        if not trafienie:
            return self.wyslij("501 5.1.7 Błędna składnia MAIL FROM")
        adres, dodatki = trafienie.group(1), trafienie.group(2)
        rozmiar = re.search(r"SIZE=(\d+)", dodatki, re.I)
        if rozmiar and int(rozmiar.group(1)) > self.k.limit:
            return self.wyslij("552 5.3.4 Wiadomość za duża")
        czesc = adres.split("@")[0].lower()
        if czesc in NADAWCY_ODRZUCANI:
            return self.wyslij(NADAWCY_ODRZUCANI[czesc])
        self.nadawca = adres
        self.adresaci = []
        self.wyslij("250 2.1.0 Nadawca przyjęty")

    def rcpt(self, argument):
        if self.nadawca is None:
            return self.wyslij("503 5.5.1 Najpierw MAIL")
        trafienie = re.match(r"TO:\s*<([^>]*)>", argument, re.I)
        if not trafienie:
            return self.wyslij("501 5.1.3 Błędna składnia RCPT TO")
        adres = trafienie.group(1).lower()
        lokalna, _, domena = adres.partition("@")
        if domena not in DOMENY:
            return self.wyslij(f"554 5.7.1 <{adres}>: odmowa przekazywania poczty (relay)")
        if lokalna in ODRZUCENIA_ADRESATA:
            return self.wyslij(ODRZUCENIA_ADRESATA[lokalna])
        if lokalna not in UZYTKOWNICY:
            return self.wyslij("550 5.1.1 Użytkownik nieznany")
        self.adresaci.append(lokalna)
        self.wyslij("250 2.1.5 Adresat przyjęty")

    def dane(self):
        if not self.adresaci:
            return self.wyslij("503 5.5.1 Najpierw RCPT")
        self.wyslij("354 Wpisz wiadomość, zakończ wierszem z samą kropką")
        tresc, rozmiar = self.tresc_data()
        if rozmiar > self.k.limit:
            return self.wyslij("552 5.3.4 Wiadomość za duża")
        if ZNACZNIK_TRESCI in tresc:
            return self.wyslij("554 5.7.1 Treść odrzucona przez filtr")
        naglowek = f"Return-Path: <{self.nadawca}>\r\nReceived: from klient by localhost with ESMTP; {time.strftime('%a, %d %b %Y %H:%M:%S %z')}\r\n"
        for uzytkownik in dict.fromkeys(self.adresaci):
            nazwa = dostarcz(self.k, uzytkownik, naglowek.encode() + tresc)
        self.zresetuj()
        self.wyslij(f"250 2.0.0 Przyjęto do kolejki {nazwa}")

    def obsluz(self):
        self.wyslij("220 localhost ESMTP serwer próbny")
        while True:
            linia = self.wiersz().decode("utf-8", "replace")
            self.k.zapisz(f"{self.adres[1]} < {linia}")
            polecenie, _, argument = linia.partition(" ")
            polecenie = polecenie.upper()
            if polecenie in ("EHLO", "HELO"):
                self.zresetuj()
                self.odpowiedz_ehlo() if polecenie == "EHLO" else self.wyslij("250 localhost")
            elif polecenie == "STARTTLS":
                if self.tls or not self.k.kontekst_tls:
                    self.wyslij("503 5.5.1 STARTTLS niedostępne")
                    continue
                self.wyslij("220 2.0.0 Gotowy do TLS")
                self.gniazdo = self.k.kontekst_tls.wrap_socket(self.gniazdo, server_side=True)
                self.tls = True
                self.bufor = b""
                self.zresetuj()
            elif polecenie == "AUTH":
                self.uwierzytelnij(argument)
            elif polecenie == "MAIL":
                self.mail(argument)
            elif polecenie == "RCPT":
                self.rcpt(argument)
            elif polecenie == "DATA":
                self.dane()
            elif polecenie == "RSET":
                self.zresetuj()
                self.wyslij("250 2.0.0 Ok")
            elif polecenie == "NOOP":
                self.wyslij("250 2.0.0 Ok")
            elif polecenie == "VRFY":
                self.wyslij("252 2.5.2 Nie weryfikuję adresów")
            elif polecenie == "QUIT":
                self.wyslij("221 2.0.0 Do widzenia")
                return
            else:
                self.wyslij("500 5.5.2 Nieznane polecenie")


def obsluz_polaczenie(gniazdo, adres, konfiguracja, tls_od_poczatku):
    gniazdo.settimeout(30)
    try:
        if tls_od_poczatku:
            gniazdo = konfiguracja.kontekst_tls.wrap_socket(gniazdo, server_side=True)
        Sesja(gniazdo, adres, konfiguracja, tls_od_poczatku).obsluz()
    except (OSError, ssl.SSLError, ConnectionError) as blad:
        konfiguracja.zapisz(f"{adres[1]} ! {blad}")
    finally:
        gniazdo.close()


def nasluchuj(port, konfiguracja, tls_od_poczatku):
    gniazdo = socket.socket()
    gniazdo.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    gniazdo.bind(("127.0.0.1", port))
    gniazdo.listen(16)
    while True:
        polaczenie, adres = gniazdo.accept()
        threading.Thread(target=obsluz_polaczenie, args=(polaczenie, adres, konfiguracja, tls_od_poczatku), daemon=True).start()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("katalog")
    parser.add_argument("port", type=int)
    parser.add_argument("--port-tls", type=int)
    parser.add_argument("--certyfikat")
    parser.add_argument("--klucz")
    parser.add_argument("--wymagaj-tls-do-auth", action="store_true")
    parser.add_argument("--wymagaj-auth", action="store_true")
    parser.add_argument("--limit-rozmiaru", type=int, default=2_000_000)
    argumenty = parser.parse_args()
    if argumenty.port_tls and not argumenty.certyfikat:
        parser.error("--port-tls wymaga --certyfikat i --klucz")
    os.makedirs(argumenty.katalog, exist_ok=True)
    konfiguracja = Konfiguracja(argumenty)
    with open(os.path.join(konfiguracja.katalog, "smtp.pid"), "w", encoding="utf-8") as plik:
        plik.write(str(os.getpid()))
    signal.signal(signal.SIGTERM, lambda *_: os._exit(0))
    if argumenty.port_tls:
        threading.Thread(target=nasluchuj, args=(argumenty.port_tls, konfiguracja, True), daemon=True).start()
    print(f"serwer-smtp-gotowy 127.0.0.1:{argumenty.port}", flush=True)
    nasluchuj(argumenty.port, konfiguracja, False)


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `swaks` · danaco-id-1276 · plik `scripts/serwer-smtp-probny.py`
