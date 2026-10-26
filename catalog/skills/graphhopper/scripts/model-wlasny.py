# skill: graphhopper
# danaco-id: danaco-id-0138
# program: graphhopper
# plik: scripts/model-wlasny.py
"""Buduje treść zapytania POST /route z modelem własnym (custom_model) dla profilu car.

Użycie: python3 model-wlasny.py --od LAT,LON --do LAT,LON [--bez-autostrad] [--bez-platnych]
        [--bez-gruntowych] [--limit-predkosci KMH]
Wynik to JSON na standardowym wyjściu, do wysłania poleceniem curl -X POST -d @plik. Współrzędne w treści są w
kolejności [lon, lat]. Zapytanie wyłącza tryb CH (ch.disable), bo model własny go nie wspiera.
"""
import argparse
import json


def punkt(tekst):
    lat, lon = (float(x) for x in tekst.split(","))
    return [lon, lat]


parser = argparse.ArgumentParser(description="Zapytanie /route z modelem własnym")
parser.add_argument("--od", required=True, type=punkt)
parser.add_argument("--do", required=True, type=punkt)
parser.add_argument("--bez-autostrad", action="store_true")
parser.add_argument("--bez-platnych", action="store_true")
parser.add_argument("--bez-gruntowych", action="store_true")
parser.add_argument("--limit-predkosci", type=int)
argumenty = parser.parse_args()

priorytet = []
if argumenty.bez_autostrad:
    priorytet.append({"if": "road_class == MOTORWAY", "multiply_by": "0"})
if argumenty.bez_platnych:
    priorytet.append({"if": "toll != NO", "multiply_by": "0"})
if argumenty.bez_gruntowych:
    priorytet.append({"if": "road_class == TRACK", "multiply_by": "0"})

model = {"priority": priorytet}
if argumenty.limit_predkosci:
    model["speed"] = [{"if": "true", "limit_to": str(argumenty.limit_predkosci)}]

zapytanie = {
    "points": [argumenty.od, argumenty.do],
    "profile": "car",
    "ch.disable": True,
    "details": ["road_class", "toll"],
    "custom_model": model,
}
print(json.dumps(zapytanie, indent=2))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `graphhopper` · danaco-id-0138 · plik `scripts/model-wlasny.py`
