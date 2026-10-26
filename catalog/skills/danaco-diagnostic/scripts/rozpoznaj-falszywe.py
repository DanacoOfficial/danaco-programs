#!/usr/bin/env python3
# skill: danaco-diagnostic
# danaco-id: danaco-id-1221
# program: danaco-diagnostic
# plik: scripts/rozpoznaj-falszywe.py
"""Sortuje alarmy dokumentu stanu na wymagające dowodu i prawdopodobnie nieprawdziwe albo niezwiązane z wydajnością.

Użycie: rozpoznaj-falszywe.py PLIK.json [--serwer NAZWA]
Wynik: wiersze `klasa<TAB>poziom<TAB>id<TAB>uzasadnienie`. Skrypt zgaduje klasę z samych pól dokumentu;
każdą klasę `do-dowodu` potwierdza się w dzienniku albo właściwym programem, a klasy pozostałe przynajmniej jednym
poleceniem z `references/falszywe-alarmy.md`.
"""
import argparse
import json
import sys
from datetime import datetime


def czas(tekst):
    if not tekst:
        return None
    try:
        return datetime.fromisoformat(tekst.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def zrodla_kontroli(serwer):
    return {zrodlo.get("zrodlo"): zrodlo for zrodlo in (serwer.get("kontrole") or {}).get("zrodla") or []}


def klasyfikuj(alarm, serwer, teraz):
    identyfikator = alarm.get("id") or ""
    obszar = alarm.get("obszar")
    if obszar == "zadanie":
        nazwa = identyfikator.split(":")[1] if identyfikator.count(":") >= 1 else ""
        for zadanie in (serwer.get("zadania") or {}).get("lista") or []:
            if zadanie.get("zadanie") == nazwa and zadanie.get("wynik_systemd") == "exec-condition":
                return "pominiete-nie-awaria", "wynik_systemd=exec-condition: warunek uruchomienia nie był spełniony, usługa pominięta"
            if zadanie.get("zadanie") == nazwa and zadanie.get("kod_wyjscia") == 1:
                return "do-dowodu", "kod wyjścia 1: sprawdź w dzienniku, czy to naruszenia wykryte przez kontrolę, czy awaria programu"
        return "do-dowodu", "alarm zadania bez wpisu w zadania.lista"
    if obszar == "config":
        return "nie-wydajnosc", "zgodność konfiguracji Danaco Code CLI z rejestrem miejsc; nie wpływa na obciążenie ani dyski"
    if identyfikator == "pamiec:oom:informacja":
        return "licznik-od-rozruchu", "suma zamknięć z braku pamięci od rozruchu; sprawdź w dzienniku jądra, kiedy była ostatnia"
    if obszar == "kontrola":
        zrodlo = zrodla_kontroli(serwer).get(identyfikator.split(":")[1] if identyfikator.count(":") >= 1 else "")
        pomiar = czas((zrodlo or {}).get("zmierzono"))
        if pomiar and teraz:
            wiek_s = int((teraz - pomiar).total_seconds())
            return "do-dowodu", f"odczyt kontroli sprzed {wiek_s // 60} min; porównaj z bieżącym polem stanu"
        return "do-dowodu", "kontrola bez czasu pomiaru"
    if alarm.get("poziom") == "informacja":
        return "informacja", "poziom informacja: nie wymaga działania w tej diagnozie, odnotuj w raporcie"
    return "do-dowodu", "alarm wbudowany z progu: potwierdź polem stanu i programem diagnostycznym"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plik")
    parser.add_argument("--serwer")
    argumenty = parser.parse_args()
    zrodlo = sys.stdin if argumenty.plik == "-" else open(argumenty.plik, encoding="utf-8")
    stan = json.load(zrodlo)
    teraz = czas(stan.get("wygenerowano"))
    for nazwa, serwer in stan.get("serwery", {}).items():
        if argumenty.serwer and nazwa != argumenty.serwer:
            continue
        if serwer.get("wylaczony"):
            print(f"serwer-wylaczony\t-\t{nazwa}\t{serwer.get('powod') or 'wyłączony'}: brak danych, nie alarm")
            continue
        for alarm in serwer.get("alarmy") or []:
            klasa, powod = klasyfikuj(alarm, serwer, teraz)
            print(f"{klasa}\t{alarm.get('poziom')}\t{alarm.get('id')}\t{powod}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-diagnostic` · danaco-id-1221 · plik `scripts/rozpoznaj-falszywe.py`
