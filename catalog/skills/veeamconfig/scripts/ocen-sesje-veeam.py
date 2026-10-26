#!/usr/bin/env python3
# skill: veeamconfig
# danaco-id: danaco-id-1220
# program: veeamconfig
# plik: scripts/ocen-sesje-veeam.py
# Ocena stanu kopii Veeam z wyniku veeamconfig session list (tryb sesje) albo session log (tryb log).
# Kody wyjścia: 0 OK, 1 UWAGA, 2 ALARM, 3 błąd danych. Użycie: ocen-sesje-veeam.py sesje|log [PLIK] [opcje]
import argparse
import re
import sys
from collections import Counter
from datetime import datetime, timedelta

FORMAT_CZASU = "%Y-%m-%d %H:%M"
KOLUMNY = re.compile(r"\s{2,}")
WIERSZ_LOGU = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \S+ \[(\w+)\] (.*)$")
POZIOMY = ("OK", "UWAGA", "ALARM", "BŁĄD DANYCH")


def wczytaj(sciezka):
    return open(sciezka, encoding="utf-8").read() if sciezka else sys.stdin.read()


def sesje(tekst):
    wiersze = [w.rstrip() for w in tekst.splitlines() if w.strip()]
    naglowek = next((i for i, w in enumerate(wiersze) if w.startswith("Job name")), None)
    if naglowek is None:
        return None
    wynik = []
    for wiersz in wiersze[naglowek + 1:]:
        if wiersz.startswith("Total amount"):
            break
        pola = KOLUMNY.split(wiersz.strip())
        if len(pola) >= 5:
            wynik.append({"zadanie": pola[0], "rodzaj": pola[1], "id": pola[2].strip("{}"), "stan": pola[3],
                          "start": datetime.strptime(pola[5] if len(pola) > 5 else pola[4], FORMAT_CZASU),
                          "koniec": pola[6] if len(pola) > 6 else ""})
    return wynik


def ocen_sesje(args):
    lista = sesje(wczytaj(args.plik))
    if lista is None:
        print("brak nagłówka 'Job name' - to nie jest wynik veeamconfig session list (bez roota: Permission denied)")
        return 3
    if not lista:
        print("werdykt: ALARM\n  powód: brak sesji kopii na liście")
        return 2
    teraz = datetime.strptime(args.teraz, FORMAT_CZASU) if args.teraz else datetime.now()
    najgorszy = 0
    nazwy = sorted({s["zadanie"] for s in lista})
    if args.zadanie:
        pominiete = [n for n in nazwy if n not in args.zadanie]
        nazwy = [n for n in nazwy if n in args.zadanie]
        for nazwa in pominiete:
            print(f"pominięto zadanie spoza --zadanie: {nazwa}")
    for zadanie in nazwy:
        swoje = sorted((s for s in lista if s["zadanie"] == zadanie), key=lambda s: s["start"])
        ostatnia = swoje[-1]
        sukcesy = [s for s in swoje if s["stan"] == "Success"]
        stany = Counter(s["stan"] for s in swoje)
        powody = []
        if not sukcesy or teraz - sukcesy[-1]["start"] > timedelta(hours=args.maks_godzin):
            powody.append(f"brak udanej kopii w ciągu {args.maks_godzin} h")
            poziom = 2
        elif ostatnia["stan"] not in ("Success", "Running"):
            powody.append(f"ostatnia sesja ma stan {ostatnia['stan']}")
            poziom = 1
        elif stany.get("Failed") or stany.get("Warning"):
            powody.append(f"na liście są sesje nieudane albo z ostrzeżeniem: {dict(stany)}")
            poziom = 1
        else:
            poziom = 0
        najgorszy = max(najgorszy, poziom)
        print(f"zadanie: {zadanie}")
        print(f"werdykt: {POZIOMY[poziom]}")
        for powod in powody:
            print(f"  powód: {powod}")
        print(f"  ostatnia sesja: {ostatnia['stan']}, start {ostatnia['start']:%Y-%m-%d %H:%M}, id {ostatnia['id']}")
        if sukcesy:
            godziny = (teraz - sukcesy[-1]["start"]).total_seconds() / 3600
            print(f"  ostatni sukces: {sukcesy[-1]['start']:%Y-%m-%d %H:%M} ({godziny:.1f} h temu)")
        print(f"  stany sesji: " + ", ".join(f"{k} {v}" for k, v in sorted(stany.items())))
        nieudane = [s["id"] for s in swoje if s["stan"] == "Failed"]
        if nieudane:
            print(f"  sesje Failed do przejrzenia (session log --id): {', '.join(nieudane)}")
    return najgorszy


def ocen_log(args):
    znaczniki, bledy, koniec = Counter(), [], ""
    for wiersz in wczytaj(args.plik).splitlines():
        m = WIERSZ_LOGU.match(wiersz.strip())
        if not m:
            continue
        czas, znacznik, tresc = m.groups()
        znaczniki[znacznik] += 1
        if znacznik != "info" and tresc not in [b for _, b in bledy]:
            bledy.append((czas, tresc))
        if tresc.startswith("Processing finished"):
            koniec = tresc
    if not znaczniki:
        print("brak wierszy dziennika sesji - to nie jest wynik veeamconfig session log")
        return 3
    print("znaczniki: " + ", ".join(f"[{k}] {v}" for k, v in sorted(znaczniki.items())))
    for czas, tresc in bledy:
        print(f"  {czas} {tresc}")
    if koniec:
        print(f"zakończenie: {koniec}")
    poziom = 2 if "error" in znaczniki else 1 if len(znaczniki) > 1 else 0
    print(f"werdykt: {POZIOMY[poziom]}")
    return poziom


def main():
    parser = argparse.ArgumentParser(description="Ocena wyników veeamconfig session list i session log")
    pod = parser.add_subparsers(dest="tryb", required=True)
    p_sesje = pod.add_parser("sesje", help="wynik veeamconfig session list")
    p_sesje.add_argument("plik", nargs="?")
    p_sesje.add_argument("--teraz", help="chwila odniesienia RRRR-MM-DD GG:MM (domyślnie bieżąca)")
    p_sesje.add_argument("--maks-godzin", type=int, default=26, help="dopuszczalny wiek ostatniego sukcesu")
    p_sesje.add_argument("--zadanie", action="append", help="oceniaj tylko to zadanie (z job list); można powtórzyć")
    p_log = pod.add_parser("log", help="wynik veeamconfig session log --id ID")
    p_log.add_argument("plik", nargs="?")
    args = parser.parse_args()
    return ocen_sesje(args) if args.tryb == "sesje" else ocen_log(args)


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `veeamconfig` · danaco-id-1220 · plik `scripts/ocen-sesje-veeam.py`
