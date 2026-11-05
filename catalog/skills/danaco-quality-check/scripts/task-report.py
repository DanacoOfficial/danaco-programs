#!/usr/bin/env python3
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/task-report.py
# Zamienia wynik `danaco-quality-check --json` na listę zadań: co dopisać, co naprawić i liczby do raportu.
# Użycie: task-report.py [PLIK.json | -]   (bez argumentu uruchamia `danaco-quality-check --quality --json` w bieżącym katalogu)
import json
import re
import subprocess
import sys

HINTS = [
    (r"zwrot|replace .* -> ", "asercja na wartość zwracaną"),
    (r"zamiana (>=|<=|>|<) na (>=|<=|>|<)|replace (>|<|>=|<=) with", "przypadek dokładnie na progu oraz tuż pod i tuż nad nim"),
    (r"zamiana stałej|replace .* with (0|1)", "wejście po obu stronach stałej i dokładna wartość wyniku z wymagań"),
    (r"zamiana (and|or|&&|\|\|)|replace (&&|\|\|)", "przypadek, w którym prawdziwy jest tylko jeden człon warunku"),
    (r"zamiana [-+*/%] na|replace [-+*/%] with", "asercja na dokładną wartość liczbową, nie na znak ani typ"),
    (r"usunięcie wywołania|pass", "asercja na skutek uboczny wywołania"),
    (r"==|!=|is not|not in", "test obu gałęzi porównania"),
]


def hint(zmiana):
    for wzor, tekst in HINTS:
        if re.search(wzor, zmiana):
            return tekst
    return "wejście, dla którego kod i kod z mutacją dają różny wynik"


def group_survivors(lista):
    grupy = {}
    for m in lista:
        if m["status"] in ("survived", "uncovered"):
            grupy.setdefault((m["file"], m["line"]), []).append(m)
    return grupy


def load_report(argumenty):
    if argumenty and argumenty[0] != "-":
        return json.load(open(argumenty[0], encoding="utf-8"))
    if argumenty:
        return json.load(sys.stdin)
    wynik = subprocess.run(["danaco-quality-check", "--quality", "--json"], capture_output=True, text=True)
    return json.loads(wynik.stdout)


def build_summary(data):
    wiersze = [f"WYNIK: {'OK' if data['ok'] else 'BLAD'} (kod {data['exit_code']}), powody: {', '.join(data['reasons']) or 'brak'}"]
    for j in data["languages"]:
        nazwa = j["language"]
        for krok in j["steps"]:
            if not krok["ok"]:
                wiersze.append(f"[{nazwa}] NAPRAW krok {krok['name']}: {krok['description']}")
                wiersze += ["    " + w for w in krok["log"].splitlines()[-6:]]
        for test in j["tests"].get("failed", []):
            wiersze.append(f"[{nazwa}] NAPRAW test nieudany: {test}")
        pokrycie = j.get("coverage")
        if pokrycie and pokrycie["uncovered"]:
            wiersze.append(f"[{nazwa}] DOPISZ test wchodzący w linie: {', '.join(pokrycie['uncovered'])}")
        mutacje = j.get("mutation")
        for (plik, linia), grupa in group_survivors((mutacje or {}).get("mutants", [])).items():
            if all(m["status"] == "uncovered" for m in grupa):
                wiersze.append(f"[{nazwa}] DOPISZ {plik}:{linia}: żaden test nie wykonuje tej linii; test, którego wejście wchodzi w tę gałąź")
                continue
            zmiany = "; ".join(dict.fromkeys(m["change"] for m in grupa))
            wskazowki = sorted({hint(m["change"]) for m in grupa})
            wiersze.append(f"[{nazwa}] DOPISZ {plik}:{linia} przeżyły ({zmiany}): {' | '.join(wskazowki)}")
        for w in j.get("vacuous_tests", []):
            etykieta = "NAPRAW" if w["severity"] == "error" else "SPRAWDZ"
            wiersze.append(f"[{nazwa}] {etykieta} {w['file']}:{w['line']} {w['test']}: {w['reason']}")
    wiersze.append("LICZBY DO RAPORTU:")
    for j in data["languages"]:
        testy, pokrycie, mutacje = j["tests"], j.get("coverage"), j.get("mutation")
        czesci = [f"testy {testy.get('run', 0)}/{testy.get('total', 0)}"]
        if pokrycie:
            czesci.append(f"pokrycie zmian {pokrycie['percent']}%")
        if mutacje:
            czesci.append(f"mutanty zabite {mutacje['killed']}/{mutacje['executed']} ({mutacje['score']}%)")
        czesci.append(f"wydmuszki {sum(1 for w in j.get('vacuous_tests', []) if w['severity'] == 'error')}")
        wiersze.append(f"  {j['language']}: " + ", ".join(czesci))
    return "\n".join(wiersze)


if __name__ == "__main__":
    data = load_report(sys.argv[1:])
    print(build_summary(data))
    sys.exit(data["exit_code"])
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/task-report.py`
