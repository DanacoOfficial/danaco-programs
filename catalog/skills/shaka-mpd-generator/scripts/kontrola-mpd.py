#!/usr/bin/env python3
# skill: shaka-mpd-generator
# danaco-id: danaco-id-1169
# program: shaka-mpd-generator
# plik: scripts/kontrola-mpd.py
"""kontrola-mpd.py MANIFEST.mpd — sprawdza manifest DASH z jednym plikiem na reprezentację (profil on-demand).

Dla każdej reprezentacji: plik z BaseURL istnieje obok manifestu, zakres inicjalizacji kończy się w pliku i zaczyna od
pudełka ftyp, zakres indeksu zaczyna się od pudełka sidx. Wykrywa też zakodowany adres bazowy (%3A, %2F), który wpisuje
mpd_generator przy --base_urls. Wypisuje liczby zestawów i reprezentacji. Kod 0: wszystko zgodne; 1: znaleziono błędy.
"""
import os
import sys
import xml.etree.ElementTree as ET

NS = {"d": "urn:mpeg:dash:schema:mpd:2011"}


def odczyt(sciezka, od, do):
    with open(sciezka, "rb") as plik:
        plik.seek(od)
        return plik.read(do - od + 1)


def main():
    if len(sys.argv) != 2 or not os.path.isfile(sys.argv[1]):
        sys.exit(__doc__)
    manifest = sys.argv[1]
    katalog = os.path.dirname(os.path.abspath(manifest))
    korzen = ET.parse(manifest).getroot()
    bledy, zestawy, reprezentacje = [], 0, 0
    for baza in korzen.findall("d:BaseURL", NS):
        if "%3A" in (baza.text or "") or "%2F" in (baza.text or ""):
            bledy.append(f"adres bazowy jest zakodowany: {baza.text}")
    for zestaw in korzen.iterfind(".//d:AdaptationSet", NS):
        zestawy += 1
        for rep in zestaw.findall("d:Representation", NS):
            reprezentacje += 1
            adres = rep.findtext("d:BaseURL", default="", namespaces=NS)
            sciezka = os.path.join(katalog, adres)
            if not adres or not os.path.isfile(sciezka):
                bledy.append(f"reprezentacja {rep.get('id')}: brak pliku {adres!r} obok manifestu")
                continue
            rozmiar = os.path.getsize(sciezka)
            baza_seg = rep.find("d:SegmentBase", NS)
            if baza_seg is None:
                continue
            inicjalizacja = baza_seg.find("d:Initialization", NS)
            zakresy = (("indeks", baza_seg.get("indexRange"), b"sidx"),
                       ("inicjalizacja", inicjalizacja.get("range") if inicjalizacja is not None else None, b"ftyp"))
            for nazwa, zakres, oczekiwane in zakresy:
                if not zakres:
                    bledy.append(f"reprezentacja {rep.get('id')}: brak zakresu {nazwa}")
                    continue
                od, do = (int(v) for v in zakres.split("-"))
                if do >= rozmiar:
                    bledy.append(f"reprezentacja {rep.get('id')}: zakres {nazwa} {zakres} poza plikiem ({rozmiar} B)")
                elif oczekiwane not in odczyt(sciezka, od, min(do, od + 11)):
                    bledy.append(f"reprezentacja {rep.get('id')}: zakres {nazwa} nie zaczyna się od pudełka {oczekiwane.decode()}")
    print(f"zestawy {zestawy} reprezentacje {reprezentacje}")
    for blad in bledy:
        print("błąd:", blad)
    print("mpd-ok" if not bledy else "mpd-z-bledami")
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shaka-mpd-generator` · danaco-id-1169 · plik `scripts/kontrola-mpd.py`
