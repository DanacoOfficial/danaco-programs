#!/usr/bin/env python3
# skill: tsserver
# danaco-id: danaco-id-0901
# program: tsserver
# plik: scripts/tsserver-zapytaj.py
"""Jedno zapytanie do tsserver (protokół JSON w wierszach, nie LSP) o plik projektu TypeScript.

Użycie: tsserver-zapytaj.py AKCJA PLIK [LINIA KOLUMNA [NOWA_NAZWA]]
AKCJA: wersja | diagnostyka | info | definicja | odwolania | zmien-nazwe
LINIA i KOLUMNA od 1 (tak liczy tsserver). Kody wyjścia: 0 odpowiedź, 1 diagnostyka z błędami,
2 błąd wywołania, brak odpowiedzi albo odpowiedź z success = false.
"""
import json
import os
import subprocess
import sys

POLECENIA = {
    "diagnostyka": "semanticDiagnosticsSync",
    "info": "quickinfo",
    "definicja": "definition",
    "odwolania": "references",
    "zmien-nazwe": "rename",
}


def zapytaj(zadania, limit=30):
    wejscie = "".join(json.dumps(z) + "\n" for z in zadania)
    proces = subprocess.run(
        ["tsserver", "--disableAutomaticTypingAcquisition"],
        input=wejscie, capture_output=True, text=True, timeout=limit,
    )
    odpowiedzi = {}
    for wiersz in proces.stdout.splitlines():
        if not wiersz.startswith("{"):
            continue
        wiadomosc = json.loads(wiersz)
        if wiadomosc.get("type") == "response":
            odpowiedzi[wiadomosc["request_seq"]] = wiadomosc
    return odpowiedzi


def wzgledna(sciezka):
    return os.path.relpath(sciezka)


def wypisz(akcja, cialo):
    if akcja == "diagnostyka":
        for d in cialo:
            print(f"{d['start']['line']}:{d['start']['offset']}: {d['category']} TS{d['code']}: {d['text']}")
        print(f"diagnostyk: {len(cialo)}")
        return 1 if any(d["category"] == "error" for d in cialo) else 0
    if akcja == "info":
        print(cialo["displayString"])
    elif akcja == "definicja":
        for miejsce in cialo:
            print(f"{wzgledna(miejsce['file'])}:{miejsce['start']['line']}:{miejsce['start']['offset']}")
    elif akcja == "odwolania":
        for ref in cialo["refs"]:
            print(f"{wzgledna(ref['file'])}:{ref['start']['line']}:{ref['start']['offset']}")
    elif akcja == "zmien-nazwe":
        for grupa in cialo["locs"]:
            print(f"{wzgledna(grupa['file'])}: {len(grupa['locs'])} miejsc")
    return 0


def main():
    argumenty = sys.argv[1:]
    if not argumenty or (argumenty[0] != "wersja" and len(argumenty) < 2):
        print(__doc__, file=sys.stderr)
        return 2
    akcja = argumenty[0]
    if akcja == "wersja":
        odpowiedz = zapytaj([{"seq": 1, "type": "request", "command": "status"}]).get(1)
        if not odpowiedz:
            return 2
        print(odpowiedz["body"]["version"])
        return 0
    if akcja not in POLECENIA:
        print(f"nieznana akcja: {akcja}", file=sys.stderr)
        return 2
    plik = os.path.abspath(argumenty[1])
    parametry = {"file": plik}
    if akcja != "diagnostyka":
        if len(argumenty) < 4:
            print("akcja wymaga LINIA i KOLUMNA", file=sys.stderr)
            return 2
        parametry.update(line=int(argumenty[2]), offset=int(argumenty[3]))
    zadania = [
        {"seq": 1, "type": "request", "command": "open", "arguments": {"file": plik}},
        {"seq": 2, "type": "request", "command": POLECENIA[akcja], "arguments": parametry},
    ]
    odpowiedz = zapytaj(zadania).get(2)
    if not odpowiedz or not odpowiedz.get("success"):
        print(f"brak odpowiedzi tsserver: {odpowiedz and odpowiedz.get('message')}", file=sys.stderr)
        return 2
    return wypisz(akcja, odpowiedz.get("body"))


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tsserver` · danaco-id-0901 · plik `scripts/tsserver-zapytaj.py`
