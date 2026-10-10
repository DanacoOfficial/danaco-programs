#!/usr/bin/env python3
# skill: pwabuilder
# danaco-id: danaco-id-1099
# program: pwabuilder
# plik: scripts/sprawdz-pwa.py
"""Sprawdza zbudowaną PWA (katalog dist/) pod kątem wymagań instalowalności: manifest, ikony, service worker, rejestracja w index.html.
Użycie: sprawdz-pwa.py KATALOG_DIST   Kod wyjścia 1, gdy czegoś brakuje. Nie zastępuje próby w przeglądarce."""
import json
import re
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: sprawdz-pwa.py KATALOG_DIST")
    dist = Path(sys.argv[1])
    wyniki = []

    def sprawdz(opis, warunek):
        wyniki.append((opis, bool(warunek)))

    manifest_plik = dist / "manifest.json"
    sprawdz("manifest.json istnieje", manifest_plik.is_file())
    manifest = json.loads(manifest_plik.read_text(encoding="utf-8")) if manifest_plik.is_file() else {}
    sprawdz("name i short_name", manifest.get("name") and manifest.get("short_name"))
    sprawdz("start_url", manifest.get("start_url"))
    sprawdz("display standalone, fullscreen lub minimal-ui", manifest.get("display") in ("standalone", "fullscreen", "minimal-ui"))
    sprawdz("theme_color i background_color", manifest.get("theme_color") and manifest.get("background_color"))
    rozmiary = {}
    for ikona in manifest.get("icons", []):
        sciezka = dist / ikona["src"]
        if sciezka.is_file():
            for rozmiar in ikona.get("sizes", "").split():
                rozmiary[rozmiar] = ikona
    sprawdz("ikona 192x192 istnieje jako plik", "192x192" in rozmiary)
    sprawdz("ikona 512x512 istnieje jako plik", "512x512" in rozmiary)
    sprawdz("sw.js istnieje i nie jest pusty", (dist / "sw.js").is_file() and (dist / "sw.js").stat().st_size > 0)
    indeks = (dist / "index.html").read_text(encoding="utf-8") if (dist / "index.html").is_file() else ""
    sprawdz("index.html linkuje manifest", re.search(r'<link[^>]+rel=["\']manifest["\']', indeks))
    sprawdz("index.html rejestruje service worker", "serviceWorker" in indeks and "register" in indeks)
    sprawdz("index.html ma viewport i lang", 'name="viewport"' in indeks and re.search(r'<html[^>]+lang=', indeks))
    for opis, ok in wyniki:
        print(f"{'ok  ' if ok else 'BRAK'} {opis}")
    sys.exit(0 if all(ok for _, ok in wyniki) else 1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwabuilder` · danaco-id-1099 · plik `scripts/sprawdz-pwa.py`
