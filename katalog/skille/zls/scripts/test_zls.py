#!/usr/bin/env python3
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from lsp_klient import LspClient

ROOT = os.path.abspath(sys.argv[1])
ROOT_ZIG = os.path.join(ROOT, "src", "root.zig")
MAIN_ZIG = os.path.join(ROOT, "src", "main.zig")
URI_ROOT = "file://" + ROOT_ZIG
URI_MAIN = "file://" + MAIN_ZIG
CONFIG = os.path.join(ROOT, "zls.json")

c = LspClient(["zls", "--config-path", CONFIG, "--log-file", os.path.join(ROOT, "zls-sesja.log")],
              cwd=ROOT, log_path=os.path.join(ROOT, "zls.rpclog"))

print("=== 1. initialize / initialized ===")
init = c.request("initialize", {
    "processId": os.getpid(), "rootUri": "file://" + ROOT,
    "capabilities": {
        "textDocument": {
            "hover": {"contentFormat": ["markdown", "plaintext"]},
            "definition": {}, "references": {}, "rename": {},
            "completion": {"completionItem": {"snippetSupport": False}},
            "formatting": {}, "codeAction": {}, "publishDiagnostics": {},
        },
        "workspace": {"workspaceFolders": True},
    },
    "workspaceFolders": [{"uri": "file://" + ROOT, "name": "projekt"}],
}, timeout=15)
caps = init.get("result", {}).get("capabilities", {})
print("capabilities kluczowe:", {k: caps.get(k) for k in
      ["definitionProvider", "referencesProvider", "hoverProvider", "completionProvider",
       "documentFormattingProvider", "renameProvider", "codeActionProvider"]})
print("serverInfo:", init.get("result", {}).get("serverInfo"))
c.notify("initialized", {})
time.sleep(0.3)

with open(ROOT_ZIG, encoding="utf-8") as f:
    root_text = f.read()
with open(MAIN_ZIG, encoding="utf-8") as f:
    main_text = f.read()
lines_root = root_text.splitlines()
lines_main = main_text.splitlines()

print("\n=== 2. didOpen root.zig -> publishDiagnostics (AST: unused local) ===")
c.notify("textDocument/didOpen", {
    "textDocument": {"uri": URI_ROOT, "languageId": "zig", "version": 1, "text": root_text}})
diag = c.wait_for_diagnostics(URI_ROOT, timeout=10)
print("diagnostics:", json.dumps(diag, ensure_ascii=False) if diag else "(brak)")

print("\n=== 3. didOpen main.zig ===")
c.notify("textDocument/didOpen", {
    "textDocument": {"uri": URI_MAIN, "languageId": "zig", "version": 1, "text": main_text}})
time.sleep(1)

call_line = next(i for i, l in enumerate(lines_main) if "projekt.netto(" in l)
call_char = lines_main[call_line].index("netto(")
decl_line = next(i for i, l in enumerate(lines_root) if "pub fn netto(" in l)
decl_char = lines_root[decl_line].index("netto(")

print("\n=== 4. textDocument/definition (main.zig: projekt.netto( -> root.zig) ===")
d = c.request("textDocument/definition",
              {"textDocument": {"uri": URI_MAIN}, "position": {"line": call_line, "character": call_char}},
              timeout=15)
print(json.dumps(d.get("result"), ensure_ascii=False))

print("\n=== 5. textDocument/references (od deklaracji w root.zig, includeDeclaration) ===")
r = c.request("textDocument/references", {
    "textDocument": {"uri": URI_ROOT},
    "position": {"line": decl_line, "character": decl_char},
    "context": {"includeDeclaration": True}}, timeout=15)
print(json.dumps(r.get("result"), ensure_ascii=False))

print("\n=== 6. textDocument/hover (netto w root.zig) ===")
h = c.request("textDocument/hover",
              {"textDocument": {"uri": URI_ROOT}, "position": {"line": decl_line, "character": decl_char}},
              timeout=10)
print(json.dumps(h.get("result"), ensure_ascii=False))

print("\n=== 7. textDocument/completion (main.zig, po 'projekt.') ===")
comp_char = lines_main[call_line].index("projekt.") + len("projekt.")
comp = c.request("textDocument/completion", {
    "textDocument": {"uri": URI_MAIN},
    "position": {"line": call_line, "character": comp_char}}, timeout=10)
items = comp.get("result")
if isinstance(items, dict):
    items = items.get("items")
names = [it.get("label") for it in (items or [])][:15]
print("etykiety uzupelnien:", names)

print("\n=== 8. textDocument/rename (netto -> kwotaNetto, z pozycji deklaracji) ===")
ren = c.request("textDocument/rename", {
    "textDocument": {"uri": URI_ROOT},
    "position": {"line": decl_line, "character": decl_char},
    "newName": "kwotaNetto"}, timeout=10)
edit = ren.get("result")
if edit:
    changes = edit.get("changes", {})
    print("pliki dotkniete rename:", {u: len(e) for u, e in changes.items()})
else:
    print("rename result:", edit)

print("\n=== 9. textDocument/codeAction (linia z nieuzywana zmienna x) ===")
unused_line = next(i for i, l in enumerate(lines_root) if "const x: i32 = 5;" in l)
ca = c.request("textDocument/codeAction", {
    "textDocument": {"uri": URI_ROOT},
    "range": {"start": {"line": unused_line, "character": 4}, "end": {"line": unused_line, "character": 25}},
    "context": {"diagnostics": (diag or {}).get("diagnostics", [])},
}, timeout=10)
actions = ca.get("result") or []
print("dostepne code actions:", [a.get("title") for a in actions])

print("\n=== 10. didChange + didSave (main.zig) -> odswiezenie diagnostyki build-on-save ===")
new_text = main_text.replace("pub fn main", "// test didChange\npub fn main")
c.notify("textDocument/didChange", {
    "textDocument": {"uri": URI_MAIN, "version": 2},
    "contentChanges": [{"text": new_text}]})
c.notify("textDocument/didSave", {"textDocument": {"uri": URI_MAIN}, "text": new_text})
diag_save = c.wait_for_diagnostics(URI_ROOT, timeout=15)
print("diagnostics po didSave (build-on-save, root.zig):",
      json.dumps(diag_save, ensure_ascii=False) if diag_save else "(brak)")

c.shutdown()
print("\n=== stderr (ostatnie linie) ===")
for l in c.stderr_lines[-6:]:
    print(l.decode("utf-8", "replace").rstrip())
