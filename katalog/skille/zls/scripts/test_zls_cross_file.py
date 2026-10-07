#!/usr/bin/env python3
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from lsp_klient import LspClient

ROOT = os.path.abspath(sys.argv[1])
MAIN_ZIG = os.path.join(ROOT, "src", "main.zig")
OBL_ZIG = os.path.join(ROOT, "src", "obliczenia.zig")
URI_MAIN = "file://" + MAIN_ZIG
URI_OBL = "file://" + OBL_ZIG
CONFIG = os.path.join(ROOT, "zls.json")

c = LspClient(["zls", "--config-path", CONFIG], cwd=ROOT,
              log_path=os.path.join(ROOT, "zls-cross.rpclog"))

init = c.request("initialize", {
    "processId": os.getpid(), "rootUri": "file://" + ROOT,
    "capabilities": {"textDocument": {"definition": {}, "references": {}, "completion": {},
                                       "rename": {}, "publishDiagnostics": {}}},
    "workspaceFolders": [{"uri": "file://" + ROOT, "name": "projekt"}],
}, timeout=15)
c.notify("initialized", {})
time.sleep(0.3)

with open(MAIN_ZIG, encoding="utf-8") as f:
    main_text = f.read()
with open(OBL_ZIG, encoding="utf-8") as f:
    obl_text = f.read()
lines_main = main_text.splitlines()
lines_obl = obl_text.splitlines()

c.notify("textDocument/didOpen", {"textDocument": {"uri": URI_MAIN, "languageId": "zig", "version": 1, "text": main_text}})
c.notify("textDocument/didOpen", {"textDocument": {"uri": URI_OBL, "languageId": "zig", "version": 1, "text": obl_text}})
print("=== diagnostyka po otwarciu obu plikow (powinno byc czysto) ===")
d1 = c.wait_for_diagnostics(URI_MAIN, timeout=6)
d2 = c.wait_for_diagnostics(URI_OBL, timeout=6)
print("main.zig:", d1)
print("obliczenia.zig:", d2)
time.sleep(2)

call_line = next(i for i, l in enumerate(lines_main) if "obliczenia.netto(" in l)
call_char = lines_main[call_line].index("netto(")

print("\n=== definition: main.zig obliczenia.netto( -> obliczenia.zig ===")
d = c.request("textDocument/definition",
              {"textDocument": {"uri": URI_MAIN}, "position": {"line": call_line, "character": call_char}},
              timeout=15)
print(json.dumps(d.get("result"), ensure_ascii=False))

decl_line = next(i for i, l in enumerate(lines_obl) if "pub fn netto(" in l)
decl_char = lines_obl[decl_line].index("netto(")

print("\n=== references: od deklaracji w obliczenia.zig (oczekujemy TEZ main.zig) ===")
r = c.request("textDocument/references", {
    "textDocument": {"uri": URI_OBL},
    "position": {"line": decl_line, "character": decl_char},
    "context": {"includeDeclaration": True}}, timeout=15)
print(json.dumps(r.get("result"), ensure_ascii=False))

print("\n=== completion: main.zig po 'obliczenia.' ===")
comp_char = lines_main[call_line].index("obliczenia.") + len("obliczenia.")
comp = c.request("textDocument/completion", {
    "textDocument": {"uri": URI_MAIN},
    "position": {"line": call_line, "character": comp_char}}, timeout=10)
items = comp.get("result")
if isinstance(items, dict):
    items = items.get("items")
print("etykiety:", [it.get("label") for it in (items or [])])

print("\n=== rename: netto -> kwotaNetto (z deklaracji w obliczenia.zig) ===")
ren = c.request("textDocument/rename", {
    "textDocument": {"uri": URI_OBL},
    "position": {"line": decl_line, "character": decl_char},
    "newName": "kwotaNetto"}, timeout=10)
edit = ren.get("result") or {}
print("pliki dotkniete:", {u: len(e) for u, e in edit.get("changes", {}).items()})

print("\n=== formatting: niesformatowany.zig ===")
with open(os.path.join(ROOT, "src", "niesformatowany.zig"), encoding="utf-8") as f:
    nf_text = f.read()
URI_NF = "file://" + os.path.join(ROOT, "src", "niesformatowany.zig")
c.notify("textDocument/didOpen", {"textDocument": {"uri": URI_NF, "languageId": "zig", "version": 1, "text": nf_text}})
time.sleep(0.5)
fmt = c.request("textDocument/formatting", {
    "textDocument": {"uri": URI_NF}, "options": {"tabSize": 4, "insertSpaces": True}}, timeout=10)
edits = fmt.get("result") or []
print("liczba edycji formatujacych:", len(edits))
if edits:
    print("przed:\n" + nf_text)
    # zastosuj edycje (zwykle jedna, obejmujaca caly dokument)
    if len(edits) == 1 and edits[0].get("range", {}).get("start") == {"line": 0, "character": 0}:
        print("po:\n" + edits[0]["newText"])

print("\n=== diagnostyka: otwarcie pliku z bledem skladni (bledny.zig) ===")
with open(os.path.join(ROOT, "src", "bledny.zig"), encoding="utf-8") as f:
    bl_text = f.read()
URI_BL = "file://" + os.path.join(ROOT, "src", "bledny.zig")
c.notify("textDocument/didOpen", {"textDocument": {"uri": URI_BL, "languageId": "zig", "version": 1, "text": bl_text}})
dbl = c.wait_for_diagnostics(URI_BL, timeout=8)
print(json.dumps(dbl, ensure_ascii=False) if dbl else "(brak)")

c.shutdown()
