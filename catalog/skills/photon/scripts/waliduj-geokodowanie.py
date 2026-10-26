# skill: photon
# danaco-id: danaco-id-0188
# program: photon
# plik: scripts/waliduj-geokodowanie.py
"""Klasyfikuje wyniki geokodowania wsadowego i liczy odsetek trafień dokładnych.

Użycie: python3 waliduj-geokodowanie.py WYNIKI.json
Wejście: lista obiektów {"zapytanie", "oczekiwane_miasto" (opcjonalne), "oczekiwany_kod" (opcjonalne), "odpowiedz"},
gdzie odpowiedz to FeatureCollection zwrócona przez Photona. Wyjście: wiersz FLAGA<TAB>zapytanie dla każdej pozycji
i podsumowanie ok=N przyblizony=N podejrzany=N brak=N odsetek_ok=P.
Flagi: OK (type=house, miasto i kod zgodne), PRZYBLIZONY (ulica lub miasto zamiast numeru), PODEJRZANY (inne miasto
lub kod niż w wejściu), BRAK (pusta odpowiedź).
"""
import json
import sys

FLAGI = ("OK", "PRZYBLIZONY", "PODEJRZANY", "BRAK")


def klasyfikuj(pozycja):
    cechy = pozycja["odpowiedz"].get("features", [])
    if not cechy:
        return "BRAK"
    wlasciwosci = cechy[0].get("properties", {})
    miasto = pozycja.get("oczekiwane_miasto")
    if miasto and wlasciwosci.get("city", "").casefold() != miasto.casefold():
        return "PODEJRZANY"
    kod = pozycja.get("oczekiwany_kod")
    if kod and wlasciwosci.get("postcode") != kod:
        return "PODEJRZANY"
    return "OK" if wlasciwosci.get("type") == "house" else "PRZYBLIZONY"


if len(sys.argv) != 2:
    sys.exit(__doc__)
with open(sys.argv[1], encoding="utf-8") as plik:
    pozycje = json.load(plik)

licznik = dict.fromkeys(FLAGI, 0)
for pozycja in pozycje:
    flaga = klasyfikuj(pozycja)
    licznik[flaga] += 1
    print(f"{flaga}\t{pozycja['zapytanie']}")
odsetek = 100.0 * licznik["OK"] / len(pozycje) if pozycje else 0.0
print(
    f"ok={licznik['OK']} przyblizony={licznik['PRZYBLIZONY']} "
    f"podejrzany={licznik['PODEJRZANY']} brak={licznik['BRAK']} odsetek_ok={odsetek:.1f}"
)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `photon` · danaco-id-0188 · plik `scripts/waliduj-geokodowanie.py`
