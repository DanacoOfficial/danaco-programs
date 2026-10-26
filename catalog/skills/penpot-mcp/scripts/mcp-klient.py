#!/usr/bin/env python3
# skill: penpot-mcp
# danaco-id: danaco-id-0589
# program: penpot-mcp
# plik: scripts/mcp-klient.py
"""Minimalny klient MCP (Streamable HTTP, odpowiedzi SSE) — diagnostyka i wywołania narzędzi bez klienta AI.
Użycie: mcp-klient.py URL lista
        mcp-klient.py URL wywolaj NARZEDZIE '{"arg": "wartość"}'
        mcp-klient.py URL kod PLIK.js            (execute_code z pliku)
        mcp-klient.py URL eksport ID PLIK.png    (export_shape do pliku; ID także 'page' albo 'selection')
URL np. http://127.0.0.1:12130/mcp. Sprawdzone 10.10.2026 z penpot-mcp 2.17."""
import json, os, sys, urllib.request
url, cmd = sys.argv[1], sys.argv[2]
sesja = {}
def rpc(method, params, id_=1):
    body = json.dumps({"jsonrpc": "2.0", "id": id_, "method": method, "params": params}).encode()
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if "id" in sesja: h["Mcp-Session-Id"] = sesja["id"]
    r = urllib.request.urlopen(urllib.request.Request(url, body, h), timeout=120)
    if r.headers.get("Mcp-Session-Id"): sesja["id"] = r.headers["Mcp-Session-Id"]
    tekst = r.read().decode()
    for linia in tekst.splitlines():                     # SSE: "data: {...}"
        if linia.startswith("data:"): return json.loads(linia[5:])
    return json.loads(tekst)
rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "klient", "version": "1"}})
if cmd == "lista":
    for t in rpc("tools/list", {}, 2)["result"]["tools"]:
        print(t["name"], "-", list(t.get("inputSchema", {}).get("properties", {}).keys()))
else:
    if cmd == "kod":
        nazwa, arg = "execute_code", {"code": open(sys.argv[3], encoding="utf-8").read()}
    elif cmd == "eksport":
        nazwa, arg = "export_shape", {"shapeId": sys.argv[3], "format": sys.argv[4].rsplit(".", 1)[-1], "filePath": os.path.abspath(sys.argv[4])}
    else:
        nazwa, arg = sys.argv[3], json.loads(sys.argv[4] if len(sys.argv) > 4 else "{}")
    w = rpc("tools/call", {"name": nazwa, "arguments": arg}, 3)
    if "error" in w: print("BŁĄD:", w["error"]); sys.exit(1)
    for c in w["result"]["content"]:
        print(c.get("text", c))
    if w["result"].get("isError") or any(str(c.get("text", "")).startswith("Tool execution failed") for c in w["result"]["content"]): sys.exit(1)

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `penpot-mcp` · danaco-id-0589 · plik `scripts/mcp-klient.py`
