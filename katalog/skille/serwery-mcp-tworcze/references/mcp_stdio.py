"""Klient MCP po stdio (JSON-RPC 2.0, jedna wiadomość = jedna linia) — diagnostyka i skrypty bez hosta AI.
Użycie: python3 mcp_stdio.py "POLECENIE SERWERA" lista
        python3 mcp_stdio.py "POLECENIE SERWERA" wywolaj NARZĘDZIE '{"arg": 1}' [NARZĘDZIE2 '{...}' ...]
Kilka wywołań w jednej sesji (ten sam proces serwera — ważne dla serwerów ze stanem, np. kanwy).
Sprawdzone 02.10.2026 z inkscape-mcp i excalidraw-mcp."""
import json, subprocess, sys, shlex, select, time
cmd, tryb = sys.argv[1], sys.argv[2]
p = subprocess.Popen(shlex.split(cmd), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open("mcp_stderr.log", "w"), text=True, bufsize=1)
def wyslij(m): p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
def odbierz(id_, limit=180):
    koniec = time.time() + limit
    while time.time() < koniec:
        r, _, _ = select.select([p.stdout], [], [], 1)
        if r:
            linia = p.stdout.readline()
            if not linia: break
            try: m = json.loads(linia)
            except ValueError: continue                      # szum na stdout (nie powinno go być)
            if m.get("id") == id_: return m
    raise TimeoutError(f"brak odpowiedzi na id={id_} (log: mcp_stderr.log)")
wyslij({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "mcp_stdio", "version": "1"}}})
info = odbierz(1)["result"]["serverInfo"]; print("serwer:", info, file=sys.stderr)
wyslij({"jsonrpc": "2.0", "method": "notifications/initialized"})
kod = 0
if tryb == "lista":
    wyslij({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    for t in odbierz(2)["result"]["tools"]:
        print(t["name"], "-", ", ".join(t.get("inputSchema", {}).get("properties", {}).keys()))
else:
    arg = sys.argv[3:]
    for i in range(0, len(arg), 2):
        wyslij({"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call", "params": {"name": arg[i], "arguments": json.loads(arg[i + 1])}})
        w = odbierz(10 + i)
        if "error" in w: print("BŁĄD", w["error"]); kod = 1; continue
        for c in w["result"].get("content", []): print(c.get("text", "")[:4000])
        if w["result"].get("isError"): kod = 1
p.stdin.close(); p.wait(timeout=30); sys.exit(kod)
