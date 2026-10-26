#!/usr/bin/env python3
# skill: playwright-mcp · danaco-id: danaco-id-1096 · program: playwright-mcp · plik: scripts/mcp-sesja.py
"""Klient próbny serwera playwright-mcp: initialize, potem kolejne narzędzia w jednej sesji przeglądarki.

Użycie: mcp-sesja.py [--katalog KATALOG] [--limit S] [--lista] [NARZĘDZIE 'JSON' ...]
--katalog serwuje katalog na wolnym porcie 127.0.0.1; napis {URL} w argumentach to adres jego korzenia.
Każda odpowiedź narzędzia idzie na stdout po wierszu "== nazwa"; błąd narzędzia oznacza "(isError)".
"""
import argparse
import functools
import http.server
import json
import socketserver
import subprocess
import sys
import threading

p = argparse.ArgumentParser()
p.add_argument("--katalog")
p.add_argument("--limit", type=int, default=120)
p.add_argument("--lista", action="store_true", help="wypisz narzędzia serwera")
p.add_argument("wywolania", nargs="*")
a = p.parse_args()
if len(a.wywolania) % 2:
    sys.exit("podaj pary: NARZĘDZIE 'JSON'")

adres = ""
if a.katalog:
    class CichaObsluga(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *argumenty):
            pass

    serwer = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(CichaObsluga, directory=a.katalog))
    serwer.daemon_threads = True
    threading.Thread(target=serwer.serve_forever, daemon=True).start()
    adres = f"http://127.0.0.1:{serwer.server_address[1]}"

proces = subprocess.Popen(["playwright-mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True)
limit_czasu = threading.Timer(a.limit, proces.kill)
limit_czasu.daemon = True
limit_czasu.start()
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


start = zapytaj("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "mcp-sesja", "version": "1"}})
info = start["result"]["serverInfo"]
print(f"serwer: {info['name']} {info['version']}")
proces.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
if a.lista:
    narzedzia = zapytaj("tools/list", {})["result"]["tools"]
    print(f"narzędzia: {len(narzedzia)}")
    for narzedzie in narzedzia:
        print(narzedzie["name"])
kod = 0
for nazwa, argumenty in zip(a.wywolania[::2], a.wywolania[1::2]):
    odp = zapytaj("tools/call", {"name": nazwa, "arguments": json.loads(argumenty.replace("{URL}", adres))})
    if "error" in odp:
        print(f"== {nazwa}: błąd protokołu {odp['error'].get('message')}")
        kod = 1
        continue
    blad = odp["result"].get("isError")
    print(f"== {nazwa}{' (isError)' if blad else ''}")
    print("\n".join(c.get("text", "") for c in odp["result"].get("content", []) if c.get("type") == "text"))
proces.kill()
sys.exit(kod)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `playwright-mcp` · danaco-id-1096 · plik `scripts/mcp-sesja.py`
