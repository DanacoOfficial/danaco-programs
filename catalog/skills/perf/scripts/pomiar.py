#!/usr/bin/env python3
# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: scripts/pomiar.py
# Pomiar programu przez sudo perf stat -r N: czas, procesor, IPC, chybienia pamięci podręcznej, przełączenia kontekstu, z rozrzutem i wstępną hipotezą.
# Użycie: pomiar.py [-r POWTORZENIA] [--json PLIK] [--opis TEKST] -- polecenie [argumenty]
# Wynik JSON jest wejściem porownaj-pomiary.py. Perf liczy liczby w ustawieniach regionalnych konta, dlatego skrypt wymusza LC_ALL=C.
import argparse
import json
import os
import subprocess
import sys

ZDARZENIA = "duration_time,task-clock,{cycles,instructions},cache-misses,context-switches,cpu-migrations,page-faults"
PROG_WYKORZYSTANIA = 0.3
PROG_OBCIAZENIA_SERWERA = 8.0
PROG_IPC_NISKIE = 0.8
PROG_IPC_WYSOKIE = 1.5
PROG_CHYBIEN_NA_TYSIAC = 10.0


def zmierz(polecenie, powtorzenia):
    srodowisko = dict(os.environ, LC_ALL="C")
    wynik = subprocess.run(
        ["sudo", "-n", "env", "LC_ALL=C", "perf", "stat", "-r", str(powtorzenia), "-x,", "-e", ZDARZENIA, "--", *polecenie],
        capture_output=True, text=True, env=srodowisko,
    )
    metryki = {}
    for wiersz in wynik.stderr.splitlines():
        pola = wiersz.split(",")
        if len(pola) < 6 or not pola[2]:
            continue
        try:
            wartosc = float(pola[0])
        except ValueError:
            continue
        rozrzut = float(pola[3].rstrip("%")) if pola[3].rstrip("%").replace(".", "").isdigit() else 0.0
        metryki[pola[2]] = {"srednia": wartosc, "blad_proc": rozrzut, "czas_liczenia_proc": float(pola[5] or 100)}
    if not metryki:
        sys.exit("perf stat nie zwrócił liczników: " + wynik.stderr.strip()[:300])
    return metryki


def pochodne(m):
    czas_ms = m["duration_time"]["srednia"] / 1e6
    zadanie_ms = m["task-clock"]["srednia"]
    cykle = m["cycles"]["srednia"]
    instrukcje = m["instructions"]["srednia"]
    return {
        "czas_ms": czas_ms,
        "procesor_ms": zadanie_ms,
        "wykorzystanie": zadanie_ms / czas_ms if czas_ms else 0.0,
        "ipc": instrukcje / cykle if cykle else 0.0,
        "chybienia_na_tysiac_instrukcji": m["cache-misses"]["srednia"] / instrukcje * 1000 if instrukcje else 0.0,
    }


def hipoteza(p):
    if p["wykorzystanie"] < PROG_WYKORZYSTANIA:
        return "czekanie: procesor zajęty krócej niż 30% czasu; szukaj poza CPU (off-CPU, I/O, sen, blokady)"
    if p["ipc"] < PROG_IPC_NISKIE and p["chybienia_na_tysiac_instrukcji"] > PROG_CHYBIEN_NA_TYSIAC:
        return "pamięć: niskie IPC przy wielu chybieniach; sprawdź kolejność dostępu do danych i strukturę danych"
    if p["ipc"] >= PROG_IPC_WYSOKIE:
        return "procesor: wysokie IPC, więc czasu ubywa tylko przez mniejszą liczbę instrukcji (algorytm, mniej pracy)"
    return "mieszane: profil (perf record -g) rozstrzygnie, który składnik dominuje"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-r", "--powtorzenia", type=int, default=5)
    parser.add_argument("--json")
    parser.add_argument("--opis", default="")
    parser.add_argument("polecenie", nargs=argparse.REMAINDER)
    argumenty = parser.parse_args()
    polecenie = [a for a in argumenty.polecenie if a != "--"] if argumenty.polecenie[:1] == ["--"] else argumenty.polecenie
    if not polecenie:
        parser.error("brak polecenia po --")
    metryki = zmierz(polecenie, argumenty.powtorzenia)
    pochodna = pochodne(metryki)
    wynik = {"opis": argumenty.opis, "polecenie": polecenie, "powtorzenia": argumenty.powtorzenia, "metryki": metryki, "pochodne": pochodna}
    print(f"polecenie: {' '.join(polecenie)}  (powtórzeń: {argumenty.powtorzenia})")
    for nazwa in ("duration_time", "task-clock", "cycles", "instructions", "cache-misses", "context-switches", "page-faults"):
        if nazwa in metryki:
            wartosc = metryki[nazwa]["srednia"]
            jednostka = " ms" if nazwa == "task-clock" else ""
            tekst = wartosc / 1e6 if nazwa == "duration_time" else wartosc
            jednostka = " ms" if nazwa == "duration_time" else jednostka
            print(f"  {nazwa:<18} {tekst:>16,.2f}{jednostka}  +- {metryki[nazwa]['blad_proc']:.2f}%  (liczono {metryki[nazwa]['czas_liczenia_proc']:.0f}% czasu)")
    print(f"  IPC {pochodna['ipc']:.2f}; chybienia/1000 instr. {pochodna['chybienia_na_tysiac_instrukcji']:.1f}; wykorzystanie procesora {pochodna['wykorzystanie']:.2f}")
    if any(v["czas_liczenia_proc"] < 95 for v in metryki.values()):
        print("  UWAGA: licznik liczony krócej niż 95% czasu (multipleksowanie); zmniejsz liczbę zdarzeń")
    obciazenie = os.getloadavg()[0]
    if obciazenie > PROG_OBCIAZENIA_SERWERA:
        print(f"  UWAGA: obciążenie serwera {obciazenie:.1f}; czas zegarowy zawyżony, ufaj czasowi procesora i licznikom")
    print(f"hipoteza: {hipoteza(pochodna)}")
    if argumenty.json:
        with open(argumenty.json, "w", encoding="utf-8") as plik:
            json.dump(wynik, plik, ensure_ascii=False, indent=1)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `scripts/pomiar.py`
