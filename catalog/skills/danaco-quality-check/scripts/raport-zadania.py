#!/usr/bin/env python3
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/raport-zadania.py
# Zamienia wynik `danaco-quality-check --json` na listę zadań: co dopisać, co naprawić i liczby do raportu.
# Użycie: raport-zadania.py [PLIK.json | -]   (bez argumentu uruchamia `danaco-quality-check --jakosc --json` w bieżącym katalogu)
import json
import re
import subprocess
import sys

PODPOWIEDZI = [
    (r"zwrot|replace .* -> ", "asercja na wartość zwracaną"),
    (r"zamiana (>=|<=|>|<) na (>=|<=|>|<)|replace (>|<|>=|<=) with", "przypadek dokładnie na progu oraz tuż pod i tuż nad nim"),
    (r"zamiana stałej|replace .* with (0|1)", "wejście po obu stronach stałej i dokładna wartość wyniku z wymagań"),
    (r"zamiana (and|or|&&|\|\|)|replace (&&|\|\|)", "przypadek, w którym prawdziwy jest tylko jeden człon warunku"),
    (r"zamiana [-+*/%] na|replace [-+*/%] with", "asercja na dokładną wartość liczbową, nie na znak ani typ"),
    (r"usunięcie wywołania|pass", "asercja na skutek uboczny wywołania"),
    (r"==|!=|is not|not in", "test obu gałęzi porównania"),
]


def podpowiedz(zmiana):
    for wzor, tekst in PODPOWIEDZI:
        if re.search(wzor, zmiana):
            return tekst
    return "wejście, dla którego kod i kod z mutacją dają różny wynik"


def grupuj(lista):
    grupy = {}
    for m in lista:
        if m["status"] in ("przezyl", "niepokryty"):
            grupy.setdefault((m["plik"], m["linia"]), []).append(m)
    return grupy


def wczytaj(argumenty):
    if argumenty and argumenty[0] != "-":
        return json.load(open(argumenty[0], encoding="utf-8"))
    if argumenty:
        return json.load(sys.stdin)
    wynik = subprocess.run(["danaco-quality-check", "--jakosc", "--json"], capture_output=True, text=True)
    return json.loads(wynik.stdout)


def raport(dane):
    wiersze = [f"WYNIK: {'OK' if dane['ok'] else 'BLAD'} (kod {dane['kod']}), powody: {', '.join(dane['powody']) or 'brak'}"]
    for j in dane["jezyki"]:
        nazwa = j["jezyk"]
        for krok in j["kroki"]:
            if not krok["ok"]:
                wiersze.append(f"[{nazwa}] NAPRAW krok {krok['nazwa']}: {krok['opis']}")
                wiersze += ["    " + w for w in krok["log"].splitlines()[-6:]]
        for test in j["testy"].get("nieudane", []):
            wiersze.append(f"[{nazwa}] NAPRAW test nieudany: {test}")
        pokrycie = j.get("pokrycie")
        if pokrycie and pokrycie["niepokryte"]:
            wiersze.append(f"[{nazwa}] DOPISZ test wchodzący w linie: {', '.join(pokrycie['niepokryte'])}")
        mutacje = j.get("mutacje")
        for (plik, linia), grupa in grupuj((mutacje or {}).get("lista", [])).items():
            if all(m["status"] == "niepokryty" for m in grupa):
                wiersze.append(f"[{nazwa}] DOPISZ {plik}:{linia}: żaden test nie wykonuje tej linii; test, którego wejście wchodzi w tę gałąź")
                continue
            zmiany = "; ".join(dict.fromkeys(m["zmiana"] for m in grupa))
            wskazowki = sorted({podpowiedz(m["zmiana"]) for m in grupa})
            wiersze.append(f"[{nazwa}] DOPISZ {plik}:{linia} przeżyły ({zmiany}): {' | '.join(wskazowki)}")
        for w in j.get("wydmuszki", []):
            etykieta = "NAPRAW" if w["waga"] == "blad" else "SPRAWDZ"
            wiersze.append(f"[{nazwa}] {etykieta} {w['plik']}:{w['linia']} {w['test']}: {w['powod']}")
    wiersze.append("LICZBY DO RAPORTU:")
    for j in dane["jezyki"]:
        testy, pokrycie, mutacje = j["testy"], j.get("pokrycie"), j.get("mutacje")
        czesci = [f"testy {testy.get('uruchomione', 0)}/{testy.get('wszystkie', 0)}"]
        if pokrycie:
            czesci.append(f"pokrycie zmian {pokrycie['procent']}%")
        if mutacje:
            czesci.append(f"mutanty zabite {mutacje['zabite']}/{mutacje['sprawdzone']} ({mutacje['wynik']}%)")
        czesci.append(f"wydmuszki {sum(1 for w in j.get('wydmuszki', []) if w['waga'] == 'blad')}")
        wiersze.append(f"  {j['jezyk']}: " + ", ".join(czesci))
    return "\n".join(wiersze)


if __name__ == "__main__":
    dane = wczytaj(sys.argv[1:])
    print(raport(dane))
    sys.exit(dane["kod"])
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/raport-zadania.py`
