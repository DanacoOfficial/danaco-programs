#!/usr/bin/env python3
# skill: krita-mcp-krita · danaco-id: danaco-id-0577 · program: krita-mcp-krita · plik: scripts/zapytanie-mostu.py
"""Wysyła jedno polecenie do mostu Krity po HTTP (bez serwera MCP): zapytanie-mostu.py AKCJA ['{"parametr": 1}'].

Akcje to te same operacje, które udostępnia krita-mcp (list_brushes, new_canvas, set_color, draw_shape, get_canvas, ...).
Wypisuje odpowiedź JSON mostu; kod 1, gdy most nie odpowiada.

Most nasłuchuje na 127.0.0.1:5678 i przyjmuje POST z obiektem {"action", "params"}; limit odpowiedzi 30 s.
"""
import json
import sys
import urllib.request


def main():
    akcja = sys.argv[1]
    parametry = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    zadanie = urllib.request.Request("http://127.0.0.1:5678", data=json.dumps({"action": akcja, "params": parametry}).encode())
    try:
        odpowiedz = urllib.request.urlopen(zadanie, timeout=30).read().decode()
    except OSError as blad:
        sys.exit(f"most nie odpowiada: {blad}")
    print(odpowiedz)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
