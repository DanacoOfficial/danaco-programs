#!/usr/bin/env python3
# skill: yaml-language-server
# danaco-id: danaco-id-0919
# program: yaml-language-server
# plik: scripts/lsp-sesja.py
"""Krótka sesja LSP po stdio: initialize, otwarcie plików, diagnostyka i wybrane żądania.

Użycie: lsp-sesja.py [--czekaj S] [--ustawienia JSON] [--jezyk ID]
                     [--zadanie METODA:PLIK[:WIERSZ:KOLUMNA]]... PLIK... -- SERWER [ARGUMENTY...]
METODA: hover, definition, references, completion, documentSymbol, formatting (wiersz i kolumna od 1).
Wypisuje diagnostykę jako plik:wiersz:kolumna: poziom [źródło:kod] komunikat, potem wynik każdego
żądania jako JSON. Kod wyjścia: 0 bez błędów, 1 jest diagnostyka poziomu błąd, 2 brak odpowiedzi
serwera na initialize.
"""
import argparse
import json
import pathlib
import queue
import subprocess
import sys
import threading
import time

JEZYKI = {".sh": "shellscript", ".bash": "shellscript", ".yaml": "yaml", ".yml": "yaml",
          ".md": "markdown", ".json": "json"}
POZIOMY = {1: "błąd", 2: "ostrzeżenie", 3: "informacja", 4: "wskazówka"}
METODY = {"hover": "textDocument/hover", "definition": "textDocument/definition",
          "references": "textDocument/references", "completion": "textDocument/completion",
          "documentSymbol": "textDocument/documentSymbol", "formatting": "textDocument/formatting"}


def argumenty():
    if "--" not in sys.argv:
        sys.exit("brak separatora -- przed poleceniem serwera")
    i = sys.argv.index("--")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--czekaj", type=float, default=3.0, help="sekundy na diagnostykę po otwarciu plików")
    p.add_argument("--ustawienia", default="{}", help="JSON dla workspace/configuration")
    p.add_argument("--jezyk", help="languageId zamiast wykrywania po rozszerzeniu")
    p.add_argument("--zadanie", action="append", default=[], help="METODA:PLIK[:WIERSZ:KOLUMNA]")
    p.add_argument("pliki", nargs="+")
    a = p.parse_args(sys.argv[1:i])
    a.serwer = sys.argv[i + 1:]
    a.ustawienia = json.loads(a.ustawienia)
    return a


class Sesja:
    def __init__(self, polecenie):
        self.proc = subprocess.Popen(polecenie, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL)
        self.kolejka = queue.Queue()
        self.licznik = 0
        threading.Thread(target=self._czytaj, daemon=True).start()

    def _czytaj(self):
        while True:
            naglowek = b""
            while b"\r\n\r\n" not in naglowek:
                znak = self.proc.stdout.read(1)
                if not znak:
                    return
                naglowek += znak
            dlugosc = next(int(w.split(b":")[1]) for w in naglowek.split(b"\r\n")
                           if w.lower().startswith(b"content-length"))
            self.kolejka.put(json.loads(self.proc.stdout.read(dlugosc)))

    def wyslij(self, metoda, parametry=None, zadanie=True):
        komunikat = {"jsonrpc": "2.0", "method": metoda, "params": parametry or {}}
        if zadanie:
            self.licznik += 1
            komunikat["id"] = self.licznik
        tresc = json.dumps(komunikat).encode()
        self.proc.stdin.write(b"Content-Length: %d\r\n\r\n" % len(tresc) + tresc)
        self.proc.stdin.flush()
        return komunikat.get("id")

    def odpowiedz(self, ident, wynik):
        tresc = json.dumps({"jsonrpc": "2.0", "id": ident, "result": wynik}).encode()
        self.proc.stdin.write(b"Content-Length: %d\r\n\r\n" % len(tresc) + tresc)
        self.proc.stdin.flush()


def parametry_zadania(zadanie):
    czesci = zadanie.split(":")
    parametry = {"textDocument": {"uri": pathlib.Path(czesci[1]).resolve().as_uri()}}
    if len(czesci) == 4:
        parametry["position"] = {"line": int(czesci[2]) - 1, "character": int(czesci[3]) - 1}
    if czesci[0] == "references":
        parametry["context"] = {"includeDeclaration": True}
    if czesci[0] == "formatting":
        parametry["options"] = {"tabSize": 2, "insertSpaces": True}
    return parametry


def main():
    a = argumenty()
    pliki = [pathlib.Path(p).resolve() for p in a.pliki]
    katalog = pliki[0].parent.as_uri()
    s = Sesja(a.serwer)
    s.wyslij("initialize", {"processId": None, "rootUri": katalog,
                            "workspaceFolders": [{"uri": katalog, "name": "projekt"}],
                            "capabilities": {"workspace": {"configuration": True},
                                             "textDocument": {"publishDiagnostics": {},
                                                              "hover": {"contentFormat": ["markdown", "plaintext"]}}},
                            "initializationOptions": a.ustawienia})
    koniec = time.time() + 60
    while True:
        try:
            m = s.kolejka.get(timeout=max(0.1, koniec - time.time()))
        except queue.Empty:
            sys.exit(2)
        if m.get("id") == 1 and "method" not in m:
            break
    # Serwer potrafi zgubić komunikaty wysłane przed odpowiedzią na initialize, stąd czekanie wyżej.
    s.wyslij("initialized", {}, zadanie=False)
    for f in pliki:
        s.wyslij("textDocument/didOpen", {"textDocument": {
            "uri": f.as_uri(), "languageId": a.jezyk or JEZYKI.get(f.suffix, "plaintext"),
            "version": 1, "text": f.read_text(encoding="utf-8")}}, zadanie=False)
    zadania, diagnostyka, wyniki = {}, {}, {}
    start = time.time()
    koniec = start + a.czekaj
    while time.time() < koniec:
        if a.zadanie and not zadania and (diagnostyka or time.time() - start > a.czekaj / 2):
            # Żądania dopiero po pierwszej diagnostyce: wcześniej serwer może nie mieć sparsowanego pliku.
            for z in a.zadanie:
                zadania[s.wyslij(METODY[z.split(":")[0]], parametry_zadania(z))] = z
        try:
            m = s.kolejka.get(timeout=0.2)
        except queue.Empty:
            continue
        if m.get("method") == "textDocument/publishDiagnostics":
            diagnostyka[m["params"]["uri"]] = m["params"]["diagnostics"]
        elif m.get("method") == "workspace/configuration":
            s.odpowiedz(m["id"], [a.ustawienia.get(x.get("section", ""), a.ustawienia)
                                  for x in m["params"]["items"]])
        elif "method" in m and "id" in m:
            s.odpowiedz(m["id"], None)
        elif m.get("id") in zadania:
            wyniki[m["id"]] = m.get("result", m.get("error"))
    bledy = 0
    for f in pliki:
        for d in diagnostyka.get(f.as_uri(), []):
            p = d["range"]["start"]
            kod = f":{d['code']}" if d.get("code") is not None else ""
            bledy += d.get("severity", 1) == 1
            print(f"{f.name}:{p['line'] + 1}:{p['character'] + 1}: {POZIOMY.get(d.get('severity', 1))} "
                  f"[{d.get('source', '')}{kod}] {d['message'].splitlines()[0]}")
    for ident, opis in zadania.items():
        print(f"== {opis}")
        print(json.dumps(wyniki.get(ident, "brak odpowiedzi"), ensure_ascii=False)[:3000])
    s.wyslij("shutdown")
    s.wyslij("exit", zadanie=False)
    try:
        s.proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        s.proc.kill()
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `yaml-language-server` · danaco-id-0919 · plik `scripts/lsp-sesja.py`
