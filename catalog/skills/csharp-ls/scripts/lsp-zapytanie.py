#!/usr/bin/env python3
# skill: csharp-ls
# danaco-id: danaco-id-0677
# program: csharp-ls
# plik: scripts/lsp-zapytanie.py
"""Pytanie do csharp-ls o symbol w pliku C#: diagnostyka, definicja, podpowiedź i odwołania.

Użycie: lsp-zapytanie.py KATALOG_PROJEKTU PLIK.cs SYMBOL [--limit SEKUNDY] [--rpclog PLIK]
Kody wyjścia: 0 serwer odpowiedział definicją, 1 brak definicji w limicie czasu, 2 błąd użycia.
"""
import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time


class KlientLsp:
    def __init__(self, polecenie, katalog):
        self.proces = subprocess.Popen(polecenie, cwd=katalog, stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.kolejka = queue.Queue()
        self.numer = 0
        self.diagnostyki = {}
        threading.Thread(target=self._czytaj, daemon=True).start()

    def _czytaj(self):
        wejscie = self.proces.stdout
        while True:
            naglowek = b""
            while not naglowek.endswith(b"\r\n\r\n"):
                znak = wejscie.read(1)
                if not znak:
                    return
                naglowek += znak
            dlugosc = int([w.split(b":")[1] for w in naglowek.split(b"\r\n") if w.lower().startswith(b"content-length")][0])
            self.kolejka.put(json.loads(wejscie.read(dlugosc)))

    def _wyslij(self, obiekt):
        dane = json.dumps(obiekt).encode("utf-8")
        self.proces.stdin.write(b"Content-Length: %d\r\n\r\n" % len(dane) + dane)
        self.proces.stdin.flush()

    def powiadom(self, metoda, parametry):
        self._wyslij({"jsonrpc": "2.0", "method": metoda, "params": parametry})

    def pytaj(self, metoda, parametry, limit=15):
        self.numer += 1
        moj = self.numer
        self._wyslij({"jsonrpc": "2.0", "id": moj, "method": metoda, "params": parametry})
        koniec = time.time() + limit
        while time.time() < koniec:
            try:
                wiadomosc = self.kolejka.get(timeout=0.5)
            except queue.Empty:
                continue
            if wiadomosc.get("method") == "textDocument/publishDiagnostics":
                self.diagnostyki[wiadomosc["params"]["uri"]] = wiadomosc["params"]["diagnostics"]
            elif "method" in wiadomosc and "id" in wiadomosc:
                self._wyslij({"jsonrpc": "2.0", "id": wiadomosc["id"], "result": None})
            elif wiadomosc.get("id") == moj:
                return wiadomosc.get("result")
        return None

    def zakoncz(self):
        self.pytaj("shutdown", {}, limit=5)
        self.powiadom("exit", {})
        self.proces.terminate()


def lokalizacja(wpis):
    wiersz = wpis["range"]["start"]["line"] + 1
    return f"{os.path.basename(wpis['uri'])}:{wiersz}"


def main():
    parser = argparse.ArgumentParser(description="Pytanie do csharp-ls o symbol w pliku C#")
    parser.add_argument("katalog")
    parser.add_argument("plik")
    parser.add_argument("symbol")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--rpclog")
    argumenty = parser.parse_args()
    katalog, plik, symbol, limit = os.path.abspath(argumenty.katalog), argumenty.plik, argumenty.symbol, argumenty.limit
    sciezka = os.path.join(katalog, plik)
    tekst = open(sciezka, encoding="utf-8").read()
    wiersze = tekst.splitlines()
    numer = next((i for i, w in enumerate(wiersze) if symbol in w), None)
    if numer is None:
        print(f"BŁĄD: symbol {symbol} nie występuje w {plik}", file=sys.stderr)
        return 2
    pozycja = {"line": numer, "character": wiersze[numer].index(symbol) + 1}
    uri = "file://" + sciezka
    dokument = {"uri": uri}

    polecenie = ["csharp-ls", "--locale", "en"]
    if argumenty.rpclog:
        polecenie += ["--rpclog", os.path.abspath(argumenty.rpclog)]
    klient = KlientLsp(polecenie, katalog)
    klient.pytaj("initialize", {"processId": os.getpid(), "rootUri": "file://" + katalog,
                                "capabilities": {}, "workspaceFolders": [{"uri": "file://" + katalog, "name": "projekt"}]}, limit=30)
    klient.powiadom("initialized", {})
    klient.powiadom("textDocument/didOpen", {"textDocument": {"uri": uri, "languageId": "csharp", "version": 1, "text": tekst}})

    definicja = None
    koniec = time.time() + limit
    while time.time() < koniec and not definicja:
        definicja = klient.pytaj("textDocument/definition", {"textDocument": dokument, "position": pozycja}, limit=10)
        if not definicja:
            time.sleep(2)
    podpowiedz = klient.pytaj("textDocument/hover", {"textDocument": dokument, "position": pozycja})
    odwolania = klient.pytaj("textDocument/references", {"textDocument": dokument, "position": pozycja,
                                                         "context": {"includeDeclaration": True}}) or []
    for diagnostyka in klient.diagnostyki.get(uri, []):
        print("diagnostyka:", diagnostyka.get("code"), diagnostyka["message"][:80])
    if definicja:
        wpis = definicja[0] if isinstance(definicja, list) else definicja
        print("definicja:", lokalizacja(wpis))
    if podpowiedz:
        tresc = podpowiedz["contents"]["value"] if isinstance(podpowiedz["contents"], dict) else str(podpowiedz["contents"])
        print("podpowiedź:", [w for w in tresc.splitlines() if w and not w.startswith("```")][0])
    print("odwołań:", len(odwolania), " ".join(lokalizacja(o) for o in odwolania))
    klient.zakoncz()
    return 0 if definicja else 1


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `csharp-ls` · danaco-id-0677 · plik `scripts/lsp-zapytanie.py`
