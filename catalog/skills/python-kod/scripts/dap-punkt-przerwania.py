#!/usr/bin/env python3
# skill: python-kod
# danaco-id: danaco-id-0839
# program: python-kod
# plik: scripts/dap-punkt-przerwania.py
"""Klient DAP bez edytora: łączy się z debugpy, stawia punkt przerwania i wypisuje zmienne lokalne.

Użycie: dap-punkt-przerwania.py HOST:PORT PLIK.py WIERSZ [--wyrazenie 'kod'] [--czas 30]
Program celu uruchom wcześniej: python-kod -m debugpy --listen HOST:PORT --wait-for-client PLIK.py
Po zatrzymaniu wypisuje stos, zmienne lokalne i wynik wyrażeń, potem wznawia program.
"""
import argparse
import itertools
import json
import os
import socket
import sys
import time


class Polaczenie:
    def __init__(self, host, port, czas):
        koniec = time.time() + czas
        while True:
            try:
                self.gniazdo = socket.create_connection((host, port), timeout=czas)
                break
            except ConnectionRefusedError:
                if time.time() > koniec:
                    raise
                time.sleep(0.2)
        self.bufor = b""
        self.numer = itertools.count(1)
        self.zdarzenia = []

    def wyslij(self, komenda, argumenty=None):
        seq = next(self.numer)
        tresc = json.dumps({"seq": seq, "type": "request", "command": komenda, "arguments": argumenty or {}}).encode()
        self.gniazdo.sendall(b"Content-Length: %d\r\n\r\n" % len(tresc) + tresc)
        return seq

    def odbierz(self):
        while b"\r\n\r\n" not in self.bufor:
            self._doczytaj()
        naglowek, self.bufor = self.bufor.split(b"\r\n\r\n", 1)
        dlugosc = int(naglowek.split(b":")[1])
        while len(self.bufor) < dlugosc:
            self._doczytaj()
        tresc, self.bufor = self.bufor[:dlugosc], self.bufor[dlugosc:]
        return json.loads(tresc)

    def _doczytaj(self):
        dane = self.gniazdo.recv(65536)
        if not dane:
            raise ConnectionError("debugpy zamknął połączenie")
        self.bufor += dane

    def czekaj(self, warunek):
        for i, wiadomosc in enumerate(self.zdarzenia):
            if warunek(wiadomosc):
                return self.zdarzenia.pop(i)
        while True:
            wiadomosc = self.odbierz()
            if warunek(wiadomosc):
                return wiadomosc
            self.zdarzenia.append(wiadomosc)

    def zapytaj(self, komenda, argumenty=None):
        seq = self.wyslij(komenda, argumenty)
        odp = self.czekaj(lambda m: m.get("type") == "response" and m.get("request_seq") == seq)
        if not odp.get("success"):
            raise RuntimeError(f"{komenda}: {odp.get('message')}")
        return odp.get("body", {})


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("adres", help="HOST:PORT serwera debugpy")
    parser.add_argument("plik")
    parser.add_argument("wiersz", type=int)
    parser.add_argument("--wyrazenie", action="append", default=[], help="wyrażenie do obliczenia w ramce")
    parser.add_argument("--czas", type=float, default=30, help="limit oczekiwania w sekundach")
    args = parser.parse_args()
    host, port = args.adres.rsplit(":", 1)
    plik = os.path.abspath(args.plik)

    dap = Polaczenie(host, int(port), args.czas)
    dap.zapytaj("initialize", {"clientID": "danaco", "adapterID": "debugpy", "pathFormat": "path",
                               "linesStartAt1": True, "columnsStartAt1": True})
    seq_attach = dap.wyslij("attach", {"justMyCode": True})
    dap.czekaj(lambda m: m.get("event") == "initialized")
    punkty = dap.zapytaj("setBreakpoints", {"source": {"path": plik}, "breakpoints": [{"line": args.wiersz}]})
    print("punkt przerwania:", "zweryfikowany" if punkty["breakpoints"][0].get("verified") else "niezweryfikowany")
    dap.zapytaj("configurationDone")
    dap.czekaj(lambda m: m.get("type") == "response" and m.get("request_seq") == seq_attach)

    stop = dap.czekaj(lambda m: m.get("event") == "stopped")
    watek = stop["body"]["threadId"]
    ramki = dap.zapytaj("stackTrace", {"threadId": watek, "levels": 10})["stackFrames"]
    print("zatrzymano:", stop["body"].get("reason"))
    for r in ramki:
        print(f"  {r['name']} ({os.path.basename(r['source']['path'])}:{r['line']})")
    zakresy = dap.zapytaj("scopes", {"frameId": ramki[0]["id"]})["scopes"]
    lokalne = next(z for z in zakresy if z["name"].lower().startswith("local"))
    for z in dap.zapytaj("variables", {"variablesReference": lokalne["variablesReference"]})["variables"]:
        if not z["name"].startswith("("):
            print(f"  {z['name']} = {z['value']}")
    for wyr in args.wyrazenie:
        wynik = dap.zapytaj("evaluate", {"expression": wyr, "frameId": ramki[0]["id"], "context": "repl"})
        print(f"  {wyr} -> {wynik['result']}")
    dap.zapytaj("continue", {"threadId": watek})
    dap.wyslij("disconnect", {"terminateDebuggee": False})
    print("wznowiono program")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ConnectionError) as blad:
        sys.exit(f"błąd DAP: {blad}")

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-kod` · danaco-id-0839 · plik `scripts/dap-punkt-przerwania.py`
