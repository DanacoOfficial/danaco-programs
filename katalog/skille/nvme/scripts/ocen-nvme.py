#!/usr/bin/env python3
# skill: nvme
# danaco-id: danaco-id-1205
# program: nvme
# plik: scripts/ocen-nvme.py
# Ocena wyniku nvme smart-log -o json (temperatura w kelwinach) albo podsumowanie nvme list -o json.
# Kody wyjścia: 0 OK, 1 UWAGA, 2 ALARM, 3 błąd danych. Użycie: ocen-nvme.py [--prog-temp C] [PLIK.json ...]
import argparse
import json
import sys

KELWIN = 273
BITY_OSTRZEZENIA = {
    0: "zapas bloków poniżej progu",
    1: "temperatura poza progiem producenta",
    2: "obniżona niezawodność podsystemu NVM",
    3: "nośnik w trybie tylko do odczytu",
    4: "awaria podtrzymania pamięci ulotnej",
    5: "pamięć trwała w trybie tylko do odczytu",
}
POZIOMY = ("OK", "UWAGA", "ALARM", "BŁĄD DANYCH")


def podsumuj_liste(dane):
    urzadzenia = dane.get("Devices", [])
    for u in urzadzenia:
        zajete = u.get("UsedBytes", 0) / 1e9
        rozmiar = u.get("PhysicalSize", 0) / 1e9
        print(f"{u.get('DevicePath')}: {u.get('ModelNumber', '?').strip()}, firmware {u.get('Firmware', '?')}, "
              f"zajęte {zajete:.0f} z {rozmiar:.0f} GB, sektor {u.get('SectorSize')} B")
    print(f"urządzenia NVMe: {len(urzadzenia)}")
    return 0


def ocen_log(log, prog_temp):
    alarmy, uwagi, info = [], [], []
    ostrzezenie = log.get("critical_warning", 0)
    for bit, opis in BITY_OSTRZEZENIA.items():
        if ostrzezenie & (1 << bit):
            alarmy.append(f"critical_warning bit {bit}: {opis}")
    temperatura = log.get("temperature", 0) - KELWIN
    info.append(f"temperatura: {temperatura} °C ({log.get('temperature')} K, próg {prog_temp} °C)")
    if temperatura >= prog_temp:
        alarmy.append(f"temperatura {temperatura} °C na progu lub wyżej")
    elif temperatura >= prog_temp - 10:
        uwagi.append(f"temperatura {temperatura} °C blisko progu {prog_temp} °C")
    zuzycie = log.get("percent_used", 0)
    info.append(f"percent_used: {zuzycie}%")
    if zuzycie >= 100:
        alarmy.append(f"percent_used {zuzycie}% - przekroczona deklarowana trwałość")
    elif zuzycie >= 80:
        uwagi.append(f"percent_used {zuzycie}% - zaplanuj wymianę")
    zapas, prog = log.get("avail_spare"), log.get("spare_thresh")
    if zapas is not None and prog is not None:
        info.append(f"avail_spare: {zapas}% (spare_thresh {prog}%)")
        if zapas <= prog:
            alarmy.append(f"avail_spare {zapas}% nie wyżej niż próg {prog}%")
        elif zapas < 50:
            uwagi.append(f"avail_spare {zapas}% - zapas maleje")
    bledy = log.get("media_errors", 0)
    info.append(f"media_errors: {bledy}")
    if bledy > 0:
        alarmy.append(f"media_errors {bledy} - nienaprawione błędy danych")
    if log.get("num_err_log_entries", 0) > 0:
        uwagi.append(f"num_err_log_entries {log['num_err_log_entries']} - przejrzyj nvme error-log")
    if log.get("critical_comp_time", 0) > 0 or log.get("warning_temp_time", 0) > 0:
        uwagi.append(f"czas powyżej progów temperatury: ostrzegawczy {log.get('warning_temp_time', 0)} min, "
                     f"krytyczny {log.get('critical_comp_time', 0)} min")
    info.append(f"power_on_hours: {log.get('power_on_hours', '?')}, unsafe_shutdowns: {log.get('unsafe_shutdowns', '?')}")
    poziom = 2 if alarmy else 1 if uwagi else 0
    return poziom, alarmy + uwagi, info


def main():
    parser = argparse.ArgumentParser(description="Ocena nvme smart-log -o json albo podsumowanie nvme list -o json")
    parser.add_argument("pliki", nargs="*", help="pliki JSON; bez plików czyta wejście")
    parser.add_argument("--prog-temp", type=int, default=70, help="próg ostrzegawczy temperatury w °C (wctemp - 273)")
    args = parser.parse_args()
    zrodla = [(p, open(p, encoding="utf-8").read()) for p in args.pliki] or [("wejście", sys.stdin.read())]
    najgorszy = 0
    for nazwa, tekst in zrodla:
        try:
            dane = json.loads(tekst)
        except json.JSONDecodeError as blad:
            print(f"{nazwa}: to nie jest JSON z nvme -o json ({blad}); bez roota smart-log kończy się Permission denied",
                  file=sys.stderr)
            najgorszy = 3
            continue
        if "error" in dane:
            wskazowka = " - uruchom nvme przez sudo" if "Permission denied" in dane["error"] else ""
            print(f"{nazwa}: werdykt: BŁĄD DANYCH ({dane['error']}{wskazowka})")
            najgorszy = 3
            continue
        if "Devices" in dane:
            podsumuj_liste(dane)
            continue
        if "critical_warning" not in dane:
            print(f"{nazwa}: brak pola critical_warning - to nie jest wynik nvme smart-log", file=sys.stderr)
            najgorszy = 3
            continue
        poziom, powody, info = ocen_log(dane, args.prog_temp)
        najgorszy = max(najgorszy, poziom)
        print(f"plik: {nazwa}")
        print(f"werdykt: {POZIOMY[poziom]}")
        for powod in powody:
            print(f"  powód: {powod}")
        for wiersz in info:
            print(f"  {wiersz}")
    return najgorszy


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nvme` · danaco-id-1205 · plik `scripts/ocen-nvme.py`
