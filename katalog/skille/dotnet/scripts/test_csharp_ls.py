#!/usr/bin/env python3
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from lsp_klient import LspClient

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
FILE = os.path.join(ROOT, "Program.cs")
URI = "file://" + FILE

c = LspClient(["csharp-ls"], cwd=ROOT, log_path=os.path.join(ROOT, "csharp-ls.rpclog"))

t0 = time.time()
init = c.request("initialize", {
    "processId": os.getpid(),
    "rootUri": "file://" + ROOT,
    "capabilities": {
        "textDocument": {
            "synchronization": {"didSave": True},
            "hover": {"contentFormat": ["plaintext", "markdown"]},
            "definition": {},
            "publishDiagnostics": {},
        },
        "workspace": {"workspaceFolders": True},
    },
    "workspaceFolders": [{"uri": "file://" + ROOT, "name": "konsola"}],
}, timeout=30)
print("== initialize ==")
print(json.dumps(init.get("result", {}).get("capabilities", {}), ensure_ascii=False)[:500])
c.notify("initialized", {})

with open(FILE, encoding="utf-8") as f:
    text = f.read()
c.notify("textDocument/didOpen", {
    "textDocument": {"uri": URI, "languageId": "csharp", "version": 1, "text": text}
})

# Diagnostyka i komunikaty logu moga przyjsc asynchronicznie w trakcie ladowania projektu.
msgs = c.drain(5.0)
for m in msgs:
    if isinstance(m, dict) and m.get("method") == "window/logMessage":
        print("LOG:", m["params"].get("message", "")[:120])
    if isinstance(m, dict) and m.get("method") == "textDocument/publishDiagnostics":
        print("DIAG:", m["params"])

# Znajdz pozycje wywolania Netto( w Main (linia z "wynik = Netto(")
lines = text.splitlines()
call_line = next(i for i, l in enumerate(lines) if "wynik = Netto(" in l)
call_char = lines[call_line].index("Netto(") + 1

print("== definition (polling, projekt sie laduje) ==")
defin = c.request_polling("textDocument/definition", {
    "textDocument": {"uri": URI},
    "position": {"line": call_line, "character": call_char},
}, tries=12, interval=3, timeout=10)
print(json.dumps(defin.get("result"), ensure_ascii=False))
print("czas do pierwszej niepustej odpowiedzi: %.1fs" % (time.time() - t0))

print("== hover na 'decimal' w sygnaturze Netto ==")
decl_line = next(i for i, l in enumerate(lines) if "static decimal Netto" in l)
decl_char = lines[decl_line].index("decimal Netto") + len("decimal ") + 1
hov = c.request("textDocument/hover", {
    "textDocument": {"uri": URI},
    "position": {"line": decl_line, "character": decl_char},
}, timeout=15)
print(json.dumps(hov.get("result"), ensure_ascii=False)[:400])

print("== references na Netto ==")
refs = c.request("textDocument/references", {
    "textDocument": {"uri": URI},
    "position": {"line": decl_line, "character": decl_char},
    "context": {"includeDeclaration": True},
}, timeout=15)
print(json.dumps(refs.get("result"), ensure_ascii=False))

c.shutdown()
print("== stderr (ostatnie 5 linii) ==")
for l in c.stderr_lines[-5:]:
    print(l.decode("utf-8", "replace").rstrip())
