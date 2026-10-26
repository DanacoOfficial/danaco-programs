#!/usr/bin/env python3
# skill: grafana
# danaco-id: danaco-id-0272
# program: grafana
# plik: scripts/sprawdz-pulpit.py
#
# Kontrola jakości pliku JSON pulpitu Grafany (eksport API albo plik provisioning).
# Użycie: sprawdz-pulpit.py PULPIT.json [...]  Kod wyjścia 1, gdy są błędy.

import json
import sys

LICZBOWE = {"timeseries", "stat", "gauge", "bargauge", "barchart", "histogram"}
Z_PROGAMI = {"stat", "gauge", "bargauge"}
MAKS_PANELI = 25
MIN_ODSWIEZANIE_S = 30
SZEROKOSC_SIATKI = 24


def paneli(pulpit):
    for panel in pulpit.get("panels", []):
        if panel.get("type") == "row":
            yield from panel.get("panels", [])
        yield panel


def sprawdz(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        pulpit = json.load(plik)
    pulpit = pulpit.get("dashboard", pulpit)
    bledy, uwagi = [], []
    if not pulpit.get("uid"):
        bledy.append("brak uid - adres pulpitu zmieni się przy każdym imporcie")
    if not pulpit.get("title"):
        bledy.append("brak tytułu")
    if pulpit.get("id") is not None:
        uwagi.append("id != null - przy provisioningu lub imporcie ustaw null")
    odswiezanie = pulpit.get("refresh")
    if odswiezanie and odswiezanie.endswith("s") and odswiezanie[:-1].isdigit():
        if int(odswiezanie[:-1]) < MIN_ODSWIEZANIE_S:
            uwagi.append(f"odświeżanie {odswiezanie} < {MIN_ODSWIEZANIE_S}s obciąża źródło danych")
    zmienne = {zmienna.get("name") for zmienna in pulpit.get("templating", {}).get("list", [])}
    lista = [panel for panel in paneli(pulpit) if panel.get("type") != "row"]
    zajete = []
    if len(lista) > MAKS_PANELI:
        uwagi.append(f"{len(lista)} paneli - pulpit przeładowany, podziel go lub zwiń w wiersze")
    for panel in lista:
        nazwa = f"panel {panel.get('id')} „{panel.get('title', '')}”"
        if not panel.get("title"):
            uwagi.append(f"{nazwa}: brak tytułu")
        zrodlo = panel.get("datasource") or {}
        uid = zrodlo.get("uid", "") if isinstance(zrodlo, dict) else str(zrodlo)
        if not uid:
            uwagi.append(f"{nazwa}: brak datasource.uid - użyje domyślnego źródła")
        elif uid.startswith("$") and uid[1:].strip("{}") not in zmienne:
            bledy.append(f"{nazwa}: zmienna źródła {uid} nie jest zdefiniowana w templating")
        if panel.get("type") in LICZBOWE:
            domyslne = panel.get("fieldConfig", {}).get("defaults", {})
            if not domyslne.get("unit"):
                uwagi.append(f"{nazwa}: brak jednostki (fieldConfig.defaults.unit)")
            if panel.get("type") in Z_PROGAMI and len(domyslne.get("thresholds", {}).get("steps", [])) < 2:
                uwagi.append(f"{nazwa}: brak progów - kolor nie niesie informacji")
        if not panel.get("description"):
            uwagi.append(f"{nazwa}: brak opisu (co mierzy, jaki stan jest dobry)")
        siatka = panel.get("gridPos")
        if not siatka:
            bledy.append(f"{nazwa}: brak gridPos")
            continue
        for x, y, szerokosc, wysokosc, inna in zajete:
            if (siatka["x"] < x + szerokosc and x < siatka["x"] + siatka["w"]
                    and siatka["y"] < y + wysokosc and y < siatka["y"] + siatka["h"]):
                bledy.append(f"{nazwa}: nachodzi na {inna}")
        zajete.append((siatka["x"], siatka["y"], siatka["w"], siatka["h"], nazwa))
        if siatka["x"] + siatka["w"] > SZEROKOSC_SIATKI:
            bledy.append(f"{nazwa}: wychodzi poza siatkę {SZEROKOSC_SIATKI} kolumn")
    for opis in bledy:
        print(f"{sciezka}: BŁĄD: {opis}")
    for opis in uwagi:
        print(f"{sciezka}: uwaga: {opis}")
    if not bledy and not uwagi:
        print(f"{sciezka}: OK ({len(lista)} paneli)")
    return bool(bledy)


if __name__ == "__main__":
    sys.exit(1 if any([sprawdz(sciezka) for sciezka in sys.argv[1:]]) else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `grafana` · danaco-id-0272 · plik `scripts/sprawdz-pulpit.py`
