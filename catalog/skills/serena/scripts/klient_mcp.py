# skill: serena
# danaco-id: danaco-id-0876
# program: serena
# plik: scripts/klient_mcp.py
"""klient_mcp.py – minimalny klient MCP (JSON-RPC przez stdio) do serwera Sereny, bez bibliotek.
Użycie w kodzie: with Mcp(["serena", "start-mcp-server", "--project", ścieżka, ...]) as m: m.call("find_symbol", {...})"""
import json, subprocess, sys, itertools

class Mcp:
    def __init__(self, polecenie):
        self.p = subprocess.Popen(polecenie, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.ids = itertools.count(1)

    def _wyslij(self, obj):
        self.p.stdin.write(json.dumps(obj) + "\n"); self.p.stdin.flush()

    def zapytanie(self, metoda, params=None):
        i = next(self.ids)
        self._wyslij({"jsonrpc": "2.0", "id": i, "method": metoda, "params": params or {}})
        while True:
            linia = self.p.stdout.readline()
            if not linia:
                raise RuntimeError("serwer MCP zakończył pracę")
            odp = json.loads(linia)
            if odp.get("id") == i:
                if "error" in odp:
                    raise RuntimeError(odp["error"])
                return odp["result"]

    def __enter__(self):
        self.zapytanie("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                      "clientInfo": {"name": "danaco-klient", "version": "1"}})
        self._wyslij({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self

    def narzedzia(self):
        return [t["name"] for t in self.zapytanie("tools/list")["tools"]]

    def call(self, nazwa, argumenty):
        w = self.zapytanie("tools/call", {"name": nazwa, "arguments": argumenty})
        return "\n".join(c.get("text", "") for c in w.get("content", []))

    def __exit__(self, *a):
        self.p.stdin.close(); self.p.terminate(); self.p.wait(timeout=10)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `serena` · danaco-id-0876 · plik `scripts/klient_mcp.py`
