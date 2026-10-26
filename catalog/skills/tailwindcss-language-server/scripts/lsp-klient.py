#!/usr/bin/env python3
# skill: tailwindcss-language-server
# danaco-id: danaco-id-0895
# program: tailwindcss-language-server
# plik: scripts/lsp-klient.py
"""Klient LSP do testów i skryptów: uruchamia serwer języka, otwiera pliki i zadaje jedno pytanie.

Użycie:
  lsp-klient.py [opcje] AKCJA PLIK [LINIA KOLUMNA [NOWA_NAZWA]] -- SERWER [ARGUMENTY...]

AKCJA: capabilities | diagnostyka | hover | completion | definition | references | rename
LINIA i KOLUMNA liczone od 1 (jak w edytorze); klient przelicza je na pozycje LSP od 0.

Opcje:
  --init JSON         initializationOptions dla initialize
  --ustawienia JSON   odpowiedzi na workspace/configuration (słownik sekcja -> wartość)
  --czekaj S          ile sekund czekać na diagnostykę albo przygotowanie serwera (domyślnie 4)
  --jezyk ID          languageId otwieranego pliku (domyślnie z rozszerzenia)
  --filtr TEKST       completion: pokaż tylko etykiety zawierające TEKST
  --limit N           completion: najwyżej N etykiet (domyślnie 20)
  --otworz PLIK       dodatkowy plik do didOpen (opcję można powtarzać)

Kody wyjścia: 0 odpowiedź otrzymana (diagnostyka: brak błędów), 1 diagnostyka zawiera błędy,
2 błąd protokołu, przekroczony czas albo serwer zakończył pracę.
"""
import json
import pathlib
import queue
import subprocess
import sys
import threading
import time

JEZYKI = {
    ".ts": "typescript", ".tsx": "typescriptreact", ".mts": "typescript", ".cts": "typescript",
    ".js": "javascript", ".jsx": "javascriptreact", ".mjs": "javascript", ".cjs": "javascript",
    ".css": "css", ".scss": "scss", ".less": "less", ".html": "html", ".vue": "vue",
    ".svelte": "svelte", ".astro": "astro", ".md": "markdown",
}
POZIOMY = {1: "błąd", 2: "ostrzeżenie", 3: "informacja", 4: "wskazówka"}


def blad(tekst):
    print(f"lsp-klient: {tekst}", file=sys.stderr)
    sys.exit(2)


def parsuj_argumenty(argv):
    if "--" not in argv:
        blad("brak separatora -- przed poleceniem serwera")
    i = argv.index("--")
    opcje, serwer = argv[:i], argv[i + 1:]
    if not serwer:
        blad("brak polecenia serwera po --")
    cfg = {"init": None, "ustawienia": {}, "czekaj": 4.0, "jezyk": None, "filtr": None,
           "limit": 20, "otworz": []}
    pozycyjne = []
    while opcje:
        a = opcje.pop(0)
        if a in ("--init", "--ustawienia", "--czekaj", "--jezyk", "--filtr", "--limit", "--otworz"):
            if not opcje:
                blad(f"opcja {a} wymaga wartości")
            v = opcje.pop(0)
            if a == "--init":
                cfg["init"] = json.loads(v)
            elif a == "--ustawienia":
                cfg["ustawienia"] = json.loads(v)
            elif a == "--czekaj":
                cfg["czekaj"] = float(v)
            elif a == "--limit":
                cfg["limit"] = int(v)
            elif a == "--otworz":
                cfg["otworz"].append(v)
            else:
                cfg[a[2:]] = v
        else:
            pozycyjne.append(a)
    if len(pozycyjne) < 2:
        blad("podaj AKCJĘ i PLIK")
    return cfg, pozycyjne, serwer


class Polaczenie:
    def __init__(self, serwer, ustawienia, korzen):
        try:
            self.proc = subprocess.Popen(serwer, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            blad(f"nie znaleziono programu {serwer[0]}")
        self.ustawienia = ustawienia
        self.korzen = korzen
        self.kolejka = queue.Queue()
        self.diagnostyka = {}
        self.nastepne_id = 1
        threading.Thread(target=self._czytaj, daemon=True).start()

    def _czytaj(self):
        strumien = self.proc.stdout
        while True:
            naglowek = b""
            while b"\r\n\r\n" not in naglowek:
                znak = strumien.read(1)
                if not znak:
                    self.kolejka.put(None)
                    return
                naglowek += znak
            dlugosc = 0
            for wiersz in naglowek.split(b"\r\n"):
                if wiersz.lower().startswith(b"content-length:"):
                    dlugosc = int(wiersz.split(b":", 1)[1])
            self.kolejka.put(json.loads(strumien.read(dlugosc)))

    def wyslij(self, obiekt):
        dane = json.dumps(obiekt).encode()
        try:
            self.proc.stdin.write(b"Content-Length: %d\r\n\r\n" % len(dane) + dane)
            self.proc.stdin.flush()
        except BrokenPipeError:
            blad("serwer zamknął wejście (zakończył pracę)")

    def powiadom(self, metoda, parametry):
        self.wyslij({"jsonrpc": "2.0", "method": metoda, "params": parametry})

    def _odpowiedz_serwerowi(self, m):
        metoda = m["method"]
        wynik = None
        if metoda == "workspace/configuration":
            wynik = [self.ustawienia.get(p.get("section", ""), {}) if p.get("section") else self.ustawienia
                     for p in m["params"].get("items", [])]
        elif metoda == "workspace/workspaceFolders":
            wynik = [{"uri": self.korzen.as_uri(), "name": self.korzen.name}]
        self.wyslij({"jsonrpc": "2.0", "id": m["id"], "result": wynik})

    def obsluz(self, m):
        if m is None:
            return False
        if "method" in m and "id" in m:
            self._odpowiedz_serwerowi(m)
        elif m.get("method") == "textDocument/publishDiagnostics":
            self.diagnostyka[m["params"]["uri"]] = m["params"]["diagnostics"]
        return True

    def zadaj(self, metoda, parametry, limit=60.0):
        ident = self.nastepne_id
        self.nastepne_id += 1
        self.wyslij({"jsonrpc": "2.0", "id": ident, "method": metoda, "params": parametry})
        koniec = time.time() + limit
        while time.time() < koniec:
            try:
                m = self.kolejka.get(timeout=0.2)
            except queue.Empty:
                continue
            if not self.obsluz(m):
                blad(f"serwer zakończył pracę przed odpowiedzią na {metoda}")
            if m.get("id") == ident and "method" not in m:
                if "error" in m:
                    blad(f"{metoda}: błąd {m['error'].get('code')}: {m['error'].get('message')}")
                return m.get("result")
        blad(f"brak odpowiedzi na {metoda} w {limit:.0f} s")

    def pompuj(self, sekundy):
        koniec = time.time() + sekundy
        while time.time() < koniec:
            try:
                m = self.kolejka.get(timeout=0.1)
            except queue.Empty:
                continue
            if not self.obsluz(m):
                return

    def zamknij(self):
        try:
            self.wyslij({"jsonrpc": "2.0", "id": 0, "method": "shutdown", "params": None})
            self.powiadom("exit", None)
            self.proc.wait(timeout=3)
        except (SystemExit, subprocess.TimeoutExpired):
            self.proc.kill()


def tekst_hover(wynik):
    if not wynik:
        return ""
    tresc = wynik.get("contents")
    if isinstance(tresc, dict):
        return tresc.get("value", "")
    if isinstance(tresc, list):
        return "\n".join(t if isinstance(t, str) else t.get("value", "") for t in tresc)
    return str(tresc)


def wzgledna(uri, korzen):
    sciezka = pathlib.Path(uri.replace("file://", "", 1))
    try:
        return str(sciezka.relative_to(korzen))
    except ValueError:
        return str(sciezka)


def main():
    cfg, poz, serwer = parsuj_argumenty(sys.argv[1:])
    akcja, plik = poz[0], pathlib.Path(poz[1]).resolve()
    if not plik.is_file():
        blad(f"brak pliku {plik}")
    korzen = pathlib.Path.cwd()
    lsp = Polaczenie(serwer, cfg["ustawienia"], korzen)
    mozliwosci = {
        "workspace": {"configuration": True, "workspaceFolders": True},
        "textDocument": {
            "publishDiagnostics": {"relatedInformation": False},
            "hover": {"contentFormat": ["plaintext", "markdown"]},
            "completion": {"completionItem": {"snippetSupport": False}},
            "synchronization": {"didSave": True},
        },
    }
    parametry = {"processId": None, "rootUri": korzen.as_uri(), "capabilities": mozliwosci,
                 "workspaceFolders": [{"uri": korzen.as_uri(), "name": korzen.name}]}
    if cfg["init"] is not None:
        parametry["initializationOptions"] = cfg["init"]
    wynik = lsp.zadaj("initialize", parametry)
    if akcja == "capabilities":
        print(json.dumps(wynik.get("capabilities", {}), ensure_ascii=False, indent=1))
        lsp.zamknij()
        return 0
    lsp.powiadom("initialized", {})
    if cfg["ustawienia"]:
        lsp.powiadom("workspace/didChangeConfiguration", {"settings": cfg["ustawienia"]})
    for p in [plik] + [pathlib.Path(x).resolve() for x in cfg["otworz"]]:
        jezyk = cfg["jezyk"] if p == plik and cfg["jezyk"] else JEZYKI.get(p.suffix, "plaintext")
        lsp.powiadom("textDocument/didOpen", {"textDocument": {
            "uri": p.as_uri(), "languageId": jezyk, "version": 1, "text": p.read_text(encoding="utf-8")}})
    lsp.pompuj(cfg["czekaj"])
    dokument = {"uri": plik.as_uri()}
    kod = 0
    if akcja == "diagnostyka":
        lista = lsp.diagnostyka.get(plik.as_uri(), [])
        for d in sorted(lista, key=lambda d: (d["range"]["start"]["line"], d["range"]["start"]["character"])):
            s = d["range"]["start"]
            poziom = POZIOMY.get(d.get("severity", 1), "błąd")
            zrodlo = f"{d.get('source', '')}:{d.get('code', '')}"
            print(f"{plik.name}:{s['line'] + 1}:{s['character'] + 1}: {poziom} [{zrodlo}] {d['message']}")
            if d.get("severity", 1) == 1:
                kod = 1
        print(f"diagnostyk: {len(lista)}")
    else:
        if len(poz) < 4:
            blad(f"akcja {akcja} wymaga LINII i KOLUMNY")
        pozycja = {"line": int(poz[2]) - 1, "character": int(poz[3]) - 1}
        pytanie = {"textDocument": dokument, "position": pozycja}
        if akcja == "hover":
            print(tekst_hover(lsp.zadaj("textDocument/hover", pytanie)))
        elif akcja == "completion":
            wynik = lsp.zadaj("textDocument/completion", pytanie)
            elementy = wynik.get("items", []) if isinstance(wynik, dict) else (wynik or [])
            etykiety = [e["label"] for e in elementy if not cfg["filtr"] or cfg["filtr"] in e["label"]]
            print(f"podpowiedzi: {len(elementy)}")
            for e in etykiety[:cfg["limit"]]:
                print(e)
        elif akcja in ("definition", "references"):
            if akcja == "references":
                pytanie["context"] = {"includeDeclaration": True}
            wynik = lsp.zadaj(f"textDocument/{akcja}", pytanie) or []
            for m in wynik if isinstance(wynik, list) else [wynik]:
                uri = m.get("uri") or m.get("targetUri")
                z = (m.get("range") or m.get("targetSelectionRange"))["start"]
                print(f"{wzgledna(uri, korzen)}:{z['line'] + 1}:{z['character'] + 1}")
        elif akcja == "rename":
            if len(poz) < 5:
                blad("rename wymaga NOWEJ_NAZWY")
            pytanie["newName"] = poz[4]
            wynik = lsp.zadaj("textDocument/rename", pytanie) or {}
            zmiany = dict(wynik.get("changes") or {})
            for dz in wynik.get("documentChanges") or []:
                zmiany.setdefault(dz["textDocument"]["uri"], []).extend(dz.get("edits", []))
            for uri, edycje in sorted(zmiany.items()):
                print(f"{wzgledna(uri, korzen)}: {len(edycje)} edycji -> {poz[4]}")
        else:
            blad(f"nieznana akcja {akcja}")
    lsp.zamknij()
    return kod


if __name__ == "__main__":
    sys.exit(main())

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailwindcss-language-server` · danaco-id-0895 · plik `scripts/lsp-klient.py`
