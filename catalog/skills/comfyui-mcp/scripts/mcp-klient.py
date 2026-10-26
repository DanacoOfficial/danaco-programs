# skill: comfyui-mcp
# danaco-id: danaco-id-0033
# program: comfyui-mcp
# plik: scripts/mcp-klient.py
import json
import select
import subprocess
import sys
import time

# Klient JSON-RPC 2.0 po stdio: jedna wiadomość w wierszu, kilka wywołań w jednej sesji serwera.
if len(sys.argv) < 2:
    sys.exit("użycie: mcp-klient.py lista | schemat NARZĘDZIE | wywolaj NARZĘDZIE JSON [NARZĘDZIE JSON ...]")
tryb = sys.argv[1]
proces = subprocess.Popen(["comfyui-mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=open("mcp-stderr.log", "w"), text=True, bufsize=1)


def wyslij(wiadomosc):
    proces.stdin.write(json.dumps(wiadomosc) + "\n")
    proces.stdin.flush()


def odbierz(numer, limit=300):
    koniec = time.time() + limit
    while time.time() < koniec:
        gotowe, _, _ = select.select([proces.stdout], [], [], 1)
        if gotowe:
            linia = proces.stdout.readline()
            if not linia:
                break
            wiadomosc = json.loads(linia)
            if wiadomosc.get("id") == numer:
                return wiadomosc
    raise TimeoutError(f"brak odpowiedzi na id={numer}, zobacz mcp-stderr.log")


wyslij({"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "mcp-klient", "version": "1"}}})
print("serwer:", odbierz(1)["result"]["serverInfo"], file=sys.stderr)
wyslij({"jsonrpc": "2.0", "method": "notifications/initialized"})
kod = 0
if tryb in ("lista", "schemat"):
    wyslij({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    narzedzia = odbierz(2)["result"]["tools"]
    if tryb == "lista":
        print(f"narzedzi: {len(narzedzia)}")
        for n in narzedzia:
            print(n["name"], "-", ", ".join(n.get("inputSchema", {}).get("properties", {})))
    else:
        for n in narzedzia:
            if n["name"] == sys.argv[2]:
                print(json.dumps(n.get("inputSchema", {}), ensure_ascii=False, indent=1))
else:
    argumenty = sys.argv[2:]
    for i in range(0, len(argumenty), 2):
        wyslij({"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call",
                "params": {"name": argumenty[i], "arguments": json.loads(argumenty[i + 1])}})
        odpowiedz = odbierz(10 + i)
        if "error" in odpowiedz:
            print("BŁĄD", odpowiedz["error"])
            kod = 1
            continue
        for czesc in odpowiedz["result"].get("content", []):
            print(czesc.get("text", "")[:6000])
        if odpowiedz["result"].get("isError"):
            kod = 1
proces.stdin.close()
try:
    proces.wait(timeout=10)
except subprocess.TimeoutExpired:
    # Po enqueue serwer trzyma obserwatora zadania i nie kończy się sam po zamknięciu wejścia.
    proces.terminate()
    proces.wait(timeout=10)
sys.exit(kod)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui-mcp` · danaco-id-0033 · plik `scripts/mcp-klient.py`
