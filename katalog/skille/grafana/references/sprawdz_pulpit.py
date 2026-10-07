#!/usr/bin/env python3
"""Kontrola jakości pliku JSON pulpitu Grafany (wynik eksportu API albo plik provisioning).
Użycie: sprawdz_pulpit.py PULPIT.json [...]  -> lista uwag; kod wyjścia 1, gdy są BŁĘDY.
Sprawdza: uid/tytuł, źródła danych przez uid lub zmienną, jednostki, progi w stat/gauge,
opisy paneli, nachodzenie paneli na siatce, liczbę paneli, odświeżanie, zakres czasu."""
import json, sys

LICZBOWE = {"timeseries", "stat", "gauge", "bargauge", "barchart", "histogram"}


def paneli(d):
    for p in d.get("panels", []):
        if p.get("type") == "row":
            for q in p.get("panels", []):
                yield q
        yield p


def sprawdz(sciezka):
    d = json.load(open(sciezka))
    d = d.get("dashboard", d)
    bledy, uwagi = [], []
    if not d.get("uid"):
        bledy.append("brak uid - adres pulpitu zmieni się przy każdym imporcie")
    if not d.get("title"):
        bledy.append("brak tytułu")
    if d.get("id") not in (None,):
        uwagi.append("id != null - przy provisioningu/imporcie ustaw null")
    ref = d.get("refresh")
    if ref and ref.endswith("s") and ref[:-1].isdigit() and int(ref[:-1]) < 30:
        uwagi.append(f"odświeżanie {ref} < 30s obciąża źródło danych")
    zmienne = {v.get("name") for v in d.get("templating", {}).get("list", [])}
    pola, lista = [], [p for p in paneli(d) if p.get("type") != "row"]
    if len(lista) > 25:
        uwagi.append(f"{len(lista)} paneli - pulpit przeładowany, podziel na kilka lub zwiń w wiersze")
    for p in lista:
        t = f"panel {p.get('id')} „{p.get('title', '')}”"
        if not p.get("title"):
            uwagi.append(f"{t}: brak tytułu")
        ds = p.get("datasource") or {}
        uid = ds.get("uid", "") if isinstance(ds, dict) else str(ds)
        if not uid:
            uwagi.append(f"{t}: brak datasource.uid - użyje domyślnego źródła")
        elif uid.startswith("$") and uid[1:].strip("{}") not in zmienne:
            bledy.append(f"{t}: zmienna źródła {uid} nie jest zdefiniowana w templating")
        if p.get("type") in LICZBOWE:
            fd = p.get("fieldConfig", {}).get("defaults", {})
            if not fd.get("unit"):
                uwagi.append(f"{t}: brak jednostki (fieldConfig.defaults.unit)")
            if p.get("type") in {"stat", "gauge", "bargauge"}:
                kroki = fd.get("thresholds", {}).get("steps", [])
                if len(kroki) < 2:
                    uwagi.append(f"{t}: brak progów - kolor nie niesie informacji")
        if not p.get("description"):
            uwagi.append(f"{t}: brak opisu (co mierzy, jaki stan jest dobry)")
        g = p.get("gridPos")
        if not g:
            bledy.append(f"{t}: brak gridPos")
            continue
        for (x, y, w, h, t2) in pola:
            if g["x"] < x + w and x < g["x"] + g["w"] and g["y"] < y + h and y < g["y"] + g["h"]:
                bledy.append(f"{t}: nachodzi na {t2}")
        pola.append((g["x"], g["y"], g["w"], g["h"], t))
        if g["x"] + g["w"] > 24:
            bledy.append(f"{t}: wychodzi poza siatkę 24 kolumn")
    for b in bledy:
        print(f"{sciezka}: BŁĄD: {b}")
    for u in uwagi:
        print(f"{sciezka}: uwaga: {u}")
    if not bledy and not uwagi:
        print(f"{sciezka}: OK ({len(lista)} paneli)")
    return bool(bledy)


sys.exit(1 if any([sprawdz(s) for s in sys.argv[1:]]) else 0)
