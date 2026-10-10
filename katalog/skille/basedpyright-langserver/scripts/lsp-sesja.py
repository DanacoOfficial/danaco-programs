#!/usr/bin/env python3
# skill: basedpyright-langserver
# danaco-id: danaco-id-0635
# program: basedpyright-langserver
# plik: scripts/lsp-sesja.py
"""Jedna sesja LSP z basedpyright-langserver: diagnostyka pliku, hover, definicja i odwołania symbolu.

Użycie: lsp-sesja.py PLIK.py [WIERSZ:KOLUMNA]   (numeracja od 1, jak w edytorze)
Katalog bieżący jest korzeniem projektu (rootUri i workspaceFolders): stamtąd serwer czyta
pyrightconfig.json albo [tool.basedpyright] w pyproject.toml. Bez workspaceFolders serwer pomija
plik konfiguracji i stosuje tryb domyślny recommended.
"""
import json
import os
import pathlib
import subprocess
import sys
import time

POLECENIE = os.environ.get("LSP_SERWER", "basedpyright-langserver")
LIMIT_S = float(os.environ.get("LSP_LIMIT_S", "60"))


def wyslij(proc, komunikat):
    dane = json.dumps(komunikat).encode("utf-8")
    proc.stdin.write(b"Content-Length: %d\r\n\r\n" % len(dane) + dane)
    proc.stdin.flush()


def odbierz(proc):
    dlugosc = 0
    while True:
        wiersz = proc.stdout.readline()
        if not wiersz:
            raise RuntimeError("serwer LSP zakończył pracę przed odpowiedzią")
        wiersz = wiersz.strip()
        if not wiersz:
            break
        if wiersz.lower().startswith(b"content-length:"):
            dlugosc = int(wiersz.split(b":")[1])
    return json.loads(proc.stdout.read(dlugosc))


def czekaj(proc, warunek):
    koniec = time.monotonic() + LIMIT_S
    while time.monotonic() < koniec:
        komunikat = odbierz(proc)
        if komunikat.get("method") in ("workspace/configuration",) and "id" in komunikat:
            wyslij(proc, {"jsonrpc": "2.0", "id": komunikat["id"],
                          "result": [None] * len(komunikat["params"]["items"])})
            continue
        if komunikat.get("method") == "client/registerCapability" and "id" in komunikat:
            wyslij(proc, {"jsonrpc": "2.0", "id": komunikat["id"], "result": None})
            continue
        if warunek(komunikat):
            return komunikat
    raise TimeoutError(f"brak odpowiedzi serwera LSP w ciągu {LIMIT_S:.0f} s")


def zapytaj(proc, ident, metoda, parametry):
    wyslij(proc, {"jsonrpc": "2.0", "id": ident, "method": metoda, "params": parametry})
    return czekaj(proc, lambda k: k.get("id") == ident and "method" not in k).get("result")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    plik = pathlib.Path(sys.argv[1]).resolve()
    uri = plik.as_uri()
    proc = subprocess.Popen([POLECENIE, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    try:
        wynik = zapytaj(proc, 1, "initialize", {
            "processId": os.getpid(), "rootUri": pathlib.Path.cwd().as_uri(),
            "workspaceFolders": [{"uri": pathlib.Path.cwd().as_uri(), "name": pathlib.Path.cwd().name}],
            "capabilities": {"textDocument": {"hover": {"contentFormat": ["plaintext"]}}}})
        print("serwer:", wynik.get("serverInfo", {}).get("name"), wynik.get("serverInfo", {}).get("version"))
        wyslij(proc, {"jsonrpc": "2.0", "method": "initialized", "params": {}})
        wyslij(proc, {"jsonrpc": "2.0", "method": "textDocument/didOpen", "params": {"textDocument": {
            "uri": uri, "languageId": "python", "version": 1, "text": plik.read_text(encoding="utf-8")}}})
        diag = czekaj(proc, lambda k: k.get("method") == "textDocument/publishDiagnostics"
                      and k["params"]["uri"] == uri)
        for d in diag["params"]["diagnostics"]:
            poczatek = d["range"]["start"]
            waga = {1: "error", 2: "warning", 3: "information", 4: "hint"}.get(d.get("severity"), "?")
            print(f"diagnostyka: {poczatek['line'] + 1}:{poczatek['character'] + 1} {waga} "
                  f"{d.get('code', '')} {d['message'].splitlines()[0]}")
        print(f"diagnostyk: {len(diag['params']['diagnostics'])}")
        if len(sys.argv) > 2:
            wiersz, kolumna = (int(x) - 1 for x in sys.argv[2].split(":"))
            poz = {"textDocument": {"uri": uri}, "position": {"line": wiersz, "character": kolumna}}
            hover = zapytaj(proc, 2, "textDocument/hover", poz)
            if hover:
                tresc = hover["contents"]
                tekst = tresc.get("value", "") if isinstance(tresc, dict) else str(tresc)
                print("hover:", " ".join(tekst.split()))
            definicje = zapytaj(proc, 3, "textDocument/definition", poz) or []
            for d in definicje if isinstance(definicje, list) else [definicje]:
                cel = d.get("uri", d.get("targetUri", ""))
                zakres = d.get("range", d.get("targetSelectionRange", {}))
                print(f"definicja: {pathlib.Path(cel.removeprefix('file://')).name}:"
                      f"{zakres.get('start', {}).get('line', -1) + 1}")
            poz["context"] = {"includeDeclaration": True}
            odwolania = zapytaj(proc, 4, "textDocument/references", poz) or []
            miejsca = sorted(f"{pathlib.Path(o['uri'].removeprefix('file://')).name}:"
                             f"{o['range']['start']['line'] + 1}" for o in odwolania)
            print(f"odwołania: {len(odwolania)} ({', '.join(miejsca)})")
        zapytaj(proc, 9, "shutdown", None)
        wyslij(proc, {"jsonrpc": "2.0", "method": "exit"})
        proc.wait(timeout=10)
    finally:
        if proc.poll() is None:
            proc.kill()


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `basedpyright-langserver` · danaco-id-0635 · plik `scripts/lsp-sesja.py`
