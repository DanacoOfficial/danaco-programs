#!/usr/bin/env python3
# skill: lua-language-server
# danaco-id: danaco-id-0777
# program: lua-language-server
# plik: scripts/lsp-sesja.py
"""Sesja LSP po stdio: initialize, otwarcie pliku, wybrane żądania, wydruk wyników w czytelnej postaci.

Użycie: lsp-sesja.py PLIK [--symbole] [--definicja W:K] [--hover W:K] [--odwolania W:K]
                       [--diagnostyka] [--formatowanie] [--czekaj S] -- POLECENIE SERWERA...
Wiersze i kolumny liczone od 1. Kod wyjścia 0 po poprawnym zamknięciu sesji, 1 przy braku odpowiedzi.
"""
import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time


class Klient:
    def __init__(self, polecenie, katalog):
        self.proc = subprocess.Popen(polecenie, cwd=katalog, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, bufsize=0)
        self.nr = 0
        self.kolejka = queue.Queue()
        self.diagnostyka = {}
        threading.Thread(target=self._czytaj, daemon=True).start()

    def _czytaj(self):
        while True:
            naglowki = b""
            while not naglowki.endswith(b"\r\n\r\n"):
                bajt = self.proc.stdout.read(1)
                if not bajt:
                    return
                naglowki += bajt
            dlugosc = 0
            for wiersz in naglowki.decode("ascii", "replace").split("\r\n"):
                if wiersz.lower().startswith("content-length:"):
                    dlugosc = int(wiersz.split(":", 1)[1])
            tresc = b""
            while len(tresc) < dlugosc:
                czesc = self.proc.stdout.read(dlugosc - len(tresc))
                if not czesc:
                    return
                tresc += czesc
            self.kolejka.put(json.loads(tresc.decode("utf-8")))

    def _wyslij(self, obiekt):
        dane = json.dumps(obiekt).encode("utf-8")
        self.proc.stdin.write(b"Content-Length: %d\r\n\r\n" % len(dane) + dane)
        self.proc.stdin.flush()

    def powiadom(self, metoda, parametry):
        self._wyslij({"jsonrpc": "2.0", "method": metoda, "params": parametry})

    def _obsluz(self, wiad):
        if "method" in wiad and "id" in wiad:
            wynik = None
            if wiad["method"] == "workspace/configuration":
                wynik = [None for _ in wiad.get("params", {}).get("items", [])]
            self._wyslij({"jsonrpc": "2.0", "id": wiad["id"], "result": wynik})
        elif wiad.get("method") == "textDocument/publishDiagnostics":
            self.diagnostyka[wiad["params"]["uri"]] = wiad["params"]["diagnostics"]

    def zadanie(self, metoda, parametry, limit=60):
        self.nr += 1
        nr = self.nr
        self._wyslij({"jsonrpc": "2.0", "id": nr, "method": metoda, "params": parametry})
        koniec = time.time() + limit
        while time.time() < koniec:
            try:
                wiad = self.kolejka.get(timeout=0.5)
            except queue.Empty:
                continue
            if wiad.get("id") == nr and "method" not in wiad:
                if "error" in wiad:
                    raise RuntimeError(f"{metoda}: {wiad['error'].get('message')}")
                return wiad.get("result")
            self._obsluz(wiad)
        raise TimeoutError(f"brak odpowiedzi na {metoda} w {limit} s")

    def odbieraj(self, sekundy):
        koniec = time.time() + sekundy
        while time.time() < koniec:
            try:
                self._obsluz(self.kolejka.get(timeout=0.3))
            except queue.Empty:
                continue


def pozycja(tekst):
    w, k = tekst.split(":")
    return {"line": int(w) - 1, "character": int(k) - 1}


def miejsce(lok):
    if "targetUri" in lok:
        uri, zakres = lok["targetUri"], lok["targetSelectionRange"]
    else:
        uri, zakres = lok["uri"], lok["range"]
    return f"{os.path.basename(uri)}:{zakres['start']['line'] + 1}:{zakres['start']['character'] + 1}"


def symbole(lista, wciecie=0):
    for s in lista or []:
        wiersz = (s.get("selectionRange") or s.get("location", {}).get("range") or s["range"])["start"]["line"] + 1
        print(f"symbol: {'  ' * wciecie}{s['name']} (rodzaj {s['kind']}, wiersz {wiersz})")
        symbole(s.get("children"), wciecie + 1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("plik")
    p.add_argument("--symbole", action="store_true")
    p.add_argument("--definicja")
    p.add_argument("--hover")
    p.add_argument("--odwolania")
    p.add_argument("--diagnostyka", action="store_true")
    p.add_argument("--formatowanie", action="store_true")
    p.add_argument("--jezyk", default="")
    p.add_argument("--czekaj", type=float, default=3.0)
    p.add_argument("--limit", type=float, default=120.0)
    if "--" not in sys.argv:
        p.error("po -- podaj polecenie serwera")
    granica = sys.argv.index("--")
    a = p.parse_args(sys.argv[1:granica])
    polecenie = sys.argv[granica + 1:]
    plik = os.path.abspath(a.plik)
    katalog = os.getcwd()
    uri = "file://" + plik
    jezyk = a.jezyk or {".rb": "ruby", ".java": "java", ".cs": "csharp", ".ex": "elixir",
                        ".exs": "elixir", ".kt": "kotlin", ".kts": "kotlin",
                        ".php": "php", ".lua": "lua"}.get(os.path.splitext(plik)[1], "plaintext")
    k = Klient(polecenie, katalog)
    try:
        init = k.zadanie("initialize", {
            "processId": os.getpid(), "rootUri": "file://" + katalog,
            "workspaceFolders": [{"uri": "file://" + katalog, "name": os.path.basename(katalog)}],
            "capabilities": {"textDocument": {
                "documentSymbol": {"hierarchicalDocumentSymbolSupport": True},
                "publishDiagnostics": {}, "hover": {"contentFormat": ["plaintext", "markdown"]},
                "definition": {"linkSupport": True}}}}, a.limit)
        info = init.get("serverInfo") or {}
        print(f"serwer: {info.get('name', '?')} {info.get('version', '')}".rstrip())
        k.powiadom("initialized", {})
        tekst = open(plik, encoding="utf-8").read()
        k.powiadom("textDocument/didOpen", {"textDocument": {"uri": uri, "languageId": jezyk,
                                                             "version": 1, "text": tekst}})
        k.odbieraj(a.czekaj)
        dok = {"textDocument": {"uri": uri}}
        if a.symbole:
            symbole(k.zadanie("textDocument/documentSymbol", dok, a.limit))
        if a.definicja:
            wynik = k.zadanie("textDocument/definition", {**dok, "position": pozycja(a.definicja)}, a.limit)
            wynik = wynik if isinstance(wynik, list) else [wynik] if wynik else []
            for m in dict.fromkeys(miejsce(lok) for lok in wynik):
                print("definicja:", m)
        if a.odwolania:
            wynik = k.zadanie("textDocument/references", {**dok, "position": pozycja(a.odwolania),
                                                          "context": {"includeDeclaration": True}}, a.limit)
            for m in dict.fromkeys(miejsce(lok) for lok in wynik or []):
                print("odwołanie:", m)
        if a.hover:
            wynik = k.zadanie("textDocument/hover", {**dok, "position": pozycja(a.hover)}, a.limit)
            tresc = (wynik or {}).get("contents", "")
            if isinstance(tresc, dict):
                tresc = tresc.get("value", "")
            elif isinstance(tresc, list):
                tresc = "\n".join(x if isinstance(x, str) else x.get("value", "") for x in tresc)
            print("hover:", " ".join(tresc.split())[:400])
        if a.formatowanie:
            zmiany = k.zadanie("textDocument/formatting", {**dok, "options": {"tabSize": 2, "insertSpaces": True}},
                               a.limit)
            print(f"formatowanie: {len(zmiany or [])} zmian")
            for z in zmiany or []:
                print(z["newText"].rstrip("\n"))
        if a.diagnostyka:
            k.odbieraj(a.czekaj)
            lista = k.diagnostyka.get(uri)
            if lista is None and init.get("capabilities", {}).get("diagnosticProvider"):
                lista = (k.zadanie("textDocument/diagnostic", dok, a.limit) or {}).get("items", [])
            for d in lista or []:
                print(f"diagnostyka: {d['range']['start']['line'] + 1}: {d.get('source', '')} "
                      f"{d.get('code', '')} {' '.join(d['message'].split())}")
        k.zadanie("shutdown", None, 30)
        k.powiadom("exit", None)
    except (TimeoutError, RuntimeError) as blad:
        print(f"błąd: {blad}", file=sys.stderr)
        k.proc.kill()
        return 1
    try:
        k.proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        k.proc.kill()
    return 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lua-language-server` · danaco-id-0777 · plik `scripts/lsp-sesja.py`
