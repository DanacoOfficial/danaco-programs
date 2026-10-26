#!/usr/bin/env python3
# skill: storybook · danaco-id: danaco-id-1108 · program: storybook · plik: scripts/stories-do-yaml.py
"""Z index.json zbudowanego Storybooka tworzy plik serii zrzutów shot-scraper multi (jedna pozycja na story).

Użycie: python3 stories-do-yaml.py sb/index.json http://127.0.0.1:PORT [katalog-zrzutow] > zrzuty.yml
Adres iframe.html?id=…&viewMode=story pokazuje samą story bez interfejsu Storybooka.
"""
import json
import sys

if len(sys.argv) < 3:
    sys.exit(__doc__)
indeks, adres = sys.argv[1], sys.argv[2].rstrip("/")
katalog = sys.argv[3] if len(sys.argv) > 3 else "zrzuty"
wpisy = json.load(open(indeks, encoding="utf-8"))["entries"].values()
for story in sorted((w for w in wpisy if w.get("type") == "story"), key=lambda w: w["id"]):
    print(f"- output: {katalog}/{story['id']}.png")
    print(f"  url: {adres}/iframe.html?id={story['id']}&viewMode=story")
    print("  selector: '#storybook-root'")
    print("  padding: 8")
    print("  wait_for: \"document.querySelector('#storybook-root > *')\"")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
