#!/usr/bin/env python3
# skill: dembrandt-mcp · danaco-id: danaco-id-1074 · program: dembrandt-mcp · plik: scripts/mcp-wywolaj.py
"""Klient próbny serwera dembrandt-mcp: initialize, potem kolejne wywołania narzędzi z wiersza poleceń.

Użycie: mcp-wywolaj.py [--strona PLIK.html] [--limit S] [--lista] [NARZEDZIE 'JSON' ...]
Napis {URL} w argumentach zastępuje adres strony serwowanej lokalnie na wolnym porcie, a {JOB}
identyfikator zadania z poprzedniej odpowiedzi. Wynik każdego narzędzia idzie na stdout jako tekst.
"""
import argparse, functools, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading

p = argparse.ArgumentParser()
p.add_argument("--strona")
p.add_argument("--limit", type=int, default=300)
p.add_argument("--lista", action="store_true", help="wypisz narzędzia serwera z parametrami")
p.add_argument("wywolania", nargs="*")
a = p.parse_args()
if len(a.wywolania) % 2:
    sys.exit("podaj pary: NARZEDZIE 'JSON'")

adres = ""
if a.strona:
    katalog = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    shutil.copy(a.strona, os.path.join(katalog, "strona.html"))

    class CichaObsluga(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *argumenty):
            pass

    obsluga = functools.partial(CichaObsluga, directory=katalog)
    serwer = socketserver.TCPServer(("127.0.0.1", 0), obsluga)
    threading.Thread(target=serwer.serve_forever, daemon=True).start()
    adres = f"http://127.0.0.1:{serwer.server_address[1]}/strona.html"

proces = subprocess.Popen(["dembrandt-mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True)
licznik = 0

def zapytaj(metoda, parametry):
    global licznik
    licznik += 1
    proces.stdin.write(json.dumps({"jsonrpc": "2.0", "id": licznik, "method": metoda, "params": parametry}) + "\n")
    proces.stdin.flush()
    for wiersz in proces.stdout:
        odp = json.loads(wiersz)
        if odp.get("id") == licznik:
            return odp
    sys.exit("serwer zakończył pracę bez odpowiedzi")

limit_czasu = threading.Timer(a.limit, proces.kill)
limit_czasu.daemon = True
limit_czasu.start()
start = zapytaj("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "mcp-wywolaj", "version": "1"}})
info = start["result"]["serverInfo"]
print(f"serwer: {info['name']} {info['version']}")
proces.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
if a.lista:
    for narzedzie in zapytaj("tools/list", {})["result"]["tools"]:
        print(narzedzie["name"], " ".join(narzedzie.get("inputSchema", {}).get("properties", {})))
job = ""
kod = 0
for nazwa, argumenty in zip(a.wywolania[::2], a.wywolania[1::2]):
    argumenty = json.loads(argumenty.replace("{URL}", adres).replace("{JOB}", job))
    odp = zapytaj("tools/call", {"name": nazwa, "arguments": argumenty})
    if "error" in odp:
        print(f"{nazwa}: błąd {odp['error'].get('message')}")
        kod = 1
        continue
    tekst = "".join(c.get("text", "") for c in odp["result"].get("content", []))
    znaleziony = re.search(r'"job_id"\s*:\s*"([^"]+)"', tekst)
    job = znaleziony.group(1) if znaleziony else job
    print(f"== {nazwa}{' (isError)' if odp['result'].get('isError') else ''}")
    print(tekst)
proces.kill()
sys.exit(kod)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dembrandt-mcp` · danaco-id-1074 · plik `scripts/mcp-wywolaj.py`
