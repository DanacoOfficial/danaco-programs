#!/usr/bin/env python3
# skill: zls
# danaco-id: danaco-id-0923
# program: zls
# plik: scripts/lsp_zig.py
"""Minimalny klient LSP dla zls do pracy bez edytora.
Użycie (z katalogu projektu Zig, tam gdzie build.zig):
  python3 lsp_zig.py diag [PLIK.zig ...]          diagnostyka wszystkich (lub podanych) plików .zig
  python3 lsp_zig.py def  PLIK LINIA KOLUMNA        definicja symbolu pod pozycją (1-indeksowane)
  python3 lsp_zig.py refs PLIK LINIA KOLUMNA        odwołania z deklaracją
  python3 lsp_zig.py hover PLIK LINIA KOLUMNA       typ i dokumentacja
  python3 lsp_zig.py rename PLIK LINIA KOLUMNA NOWA  podgląd zmian (nic nie zapisuje)
Zmienne: ZLS_CZEKAJ (s, domyślnie 4) – ile czekać na diagnostykę; ZLS_START (s, domyślnie 2) – ile czekać
przed zapytaniem o pozycję; ZLS_LOG=plik – zapis dziennika zls do pliku.
zls.json w katalogu projektu jest przekazywany przez --config-path (np. enable_build_on_save)."""
import json, os, pathlib, subprocess, sys, time, threading, queue

def uri(p): return pathlib.Path(p).resolve().as_uri()

class Klient:
    def __init__(self, katalog):
        polecenie = ["zls"]
        if os.environ.get("ZLS_LOG"):
            polecenie += ["--enable-stderr-logs", "--log-level", "debug"]
        konfiguracja = os.path.join(katalog, "zls.json")
        if os.path.exists(konfiguracja):   # zls sam szuka zls.json tylko w ~/.config i /etc
            polecenie += ["--config-path", konfiguracja]
        self.p = subprocess.Popen(polecenie, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=open(os.environ["ZLS_LOG"], "w") if os.environ.get("ZLS_LOG") else subprocess.DEVNULL, cwd=katalog)
        self.n = 0; self.odp = {}; self.diag = {}; self.q = queue.Queue()
        threading.Thread(target=self._czytaj, daemon=True).start()
        self.zadanie("initialize", {"processId": os.getpid(), "rootUri": uri(katalog),
                                    "workspaceFolders": [{"uri": uri(katalog), "name": "projekt"}],
                                    "capabilities": {"textDocument": {"publishDiagnostics": {}},
                                                     "workspace": {"configuration": True, "workspaceFolders": True}}})
        self.powiadom("initialized", {})
    def _wyslij(self, m):
        b = json.dumps(m).encode(); self.p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(b) + b); self.p.stdin.flush()
    def _czytaj(self):
        f = self.p.stdout
        while True:
            dl = None
            while True:
                l = f.readline()
                if not l: return
                if l in (b"\r\n", b"\n"): break
                if l.lower().startswith(b"content-length:"): dl = int(l.split(b":")[1])
            m = json.loads(f.read(dl))
            if m.get("method") == "textDocument/publishDiagnostics":
                self.diag[m["params"]["uri"]] = m["params"]["diagnostics"]
            elif "id" in m and "method" in m:          # żądanie serwera do klienta
                if m["method"] == "workspace/configuration":
                    wynik = [None for _ in m["params"].get("items", [])]   # brak nadpisań – zls użyje zls.json
                else:
                    wynik = None
                self._wyslij({"jsonrpc": "2.0", "id": m["id"], "result": wynik})
            elif "id" in m:
                self.q.put(m)
    def zadanie(self, metoda, params, limit=30):
        self.n += 1; nid = self.n
        self._wyslij({"jsonrpc": "2.0", "id": nid, "method": metoda, "params": params})
        koniec = time.time() + limit
        while time.time() < koniec:
            m = self.q.get(timeout=limit)
            if m.get("id") == nid:
                return m.get("result")
        raise TimeoutError(metoda)
    def powiadom(self, metoda, params): self._wyslij({"jsonrpc": "2.0", "method": metoda, "params": params})
    def otworz(self, plik):
        self.powiadom("textDocument/didOpen", {"textDocument": {"uri": uri(plik), "languageId": "zig", "version": 1,
                                                                "text": open(plik, encoding="utf-8").read()}})
    def zamknij(self):
        try: self.zadanie("shutdown", None, 5); self.powiadom("exit", None)
        except Exception: pass
        self.p.wait(timeout=5)

def pozycja(pl, li, ko): return {"textDocument": {"uri": uri(pl)}, "position": {"line": int(li) - 1, "character": int(ko) - 1}}
def miejsce(loc):
    p = pathlib.Path(loc["uri"].removeprefix("file://")); r = loc["range"]["start"]
    return f"{os.path.relpath(p)}:{r['line'] + 1}:{r['character'] + 1}"

def main():
    pol, arg = sys.argv[1], sys.argv[2:]
    k = Klient(os.getcwd())
    try:
        if pol == "diag":
            pliki = arg or [str(p) for p in pathlib.Path(".").rglob("*.zig") if ".zig-cache" not in p.parts and "zig-out" not in p.parts]
            for p in pliki: k.otworz(p)
            time.sleep(float(os.environ.get("ZLS_CZEKAJ", "4")))
            n = 0
            for p in pliki:
                for d in k.diag.get(uri(p), []):
                    s = d["range"]["start"]; n += 1
                    print(f"{p}:{s['line'] + 1}:{s['character'] + 1}: {d.get('source', 'zls')}: {d['message']}")
            print(f"diagnostyk: {n} w {len(pliki)} plikach"); sys.exit(1 if n else 0)
        pl, li, ko = arg[:3]; k.otworz(pl)
        time.sleep(float(os.environ.get("ZLS_START", "2")))   # zls musi najpierw przeczytać build.zig (moduły)
        if pol == "def":
            w = k.zadanie("textDocument/definition", pozycja(pl, li, ko)) or []
            for loc in (w if isinstance(w, list) else [w]): print(miejsce(loc))
        elif pol == "refs":
            p = pozycja(pl, li, ko); p["context"] = {"includeDeclaration": True}
            for loc in k.zadanie("textDocument/references", p) or []: print(miejsce(loc))
        elif pol == "hover":
            w = k.zadanie("textDocument/hover", pozycja(pl, li, ko)); print((w or {}).get("contents", {}).get("value", "(brak)"))
        elif pol == "rename":
            p = pozycja(pl, li, ko); p["newName"] = arg[3]
            w = k.zadanie("textDocument/rename", p) or {}
            for u, edycje in (w.get("changes") or {}).items():
                for e in edycje: print(f"{miejsce({'uri': u, 'range': e['range']})} → {e['newText']}")
    finally:
        k.zamknij()

if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zls` · danaco-id-0923 · plik `scripts/lsp_zig.py`
