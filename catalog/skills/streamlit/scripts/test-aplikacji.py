#!/danaco-nexus/danaco-programs/code/python/srodowiska/dane/bin/python
# skill: streamlit
# danaco-id: danaco-id-0220
# program: streamlit
# plik: scripts/test-aplikacji.py
"""Wykonuje aplikację Streamlit bez serwera i przeglądarki (streamlit.testing.v1.AppTest).

Użycie: test-aplikacji.py APLIKACJA.py [ETYKIETA_SUWAKA=WARTOŚĆ ...]
Wypisuje tytuł, liczbę wierszy pierwszej tabeli, teksty Markdown i liczbę wyjątków; dla każdej pary
ETYKIETA=WARTOŚĆ ustawia suwak o tej etykiecie, wykonuje aplikację ponownie i wypisuje stan.
Kod 0 — aplikacja bez wyjątków; kod 1 — wyjątek w aplikacji; kod 2 — brak suwaka o podanej etykiecie.
"""
import logging
import os
import sys

from streamlit.testing.v1 import AppTest


def stan(at, opis):
    tytul = at.title[0].value if at.title else "-"
    wiersze = len(at.dataframe[0].value) if at.dataframe else 0
    teksty = " | ".join(m.value for m in at.markdown)
    print(f"{opis}: tytuł={tytul} wiersze={wiersze} {teksty}".rstrip())
    for wyjatek in at.exception:
        print("wyjątek:", wyjatek.value)
    return len(at.exception) == 0


def main():
    if len(sys.argv) < 2:
        sys.exit("użycie: test-aplikacji.py APLIKACJA.py [ETYKIETA=WARTOŚĆ ...]")
    logging.getLogger("streamlit").setLevel(logging.ERROR)
    sciezka = os.path.abspath(sys.argv[1])
    if not os.path.isfile(sciezka):
        sys.exit(f"brak pliku aplikacji: {sciezka}")
    at = AppTest.from_file(sciezka).run(timeout=60)
    poprawna = stan(at, "start")
    for para in sys.argv[2:]:
        etykieta, wartosc = para.split("=", 1)
        suwaki = [s for s in at.slider if s.label == etykieta]
        if not suwaki:
            print(f"brak suwaka: {etykieta}", file=sys.stderr)
            sys.exit(2)
        suwaki[0].set_value(type(suwaki[0].value)(wartosc)).run(timeout=60)
        poprawna = stan(at, f"{etykieta}={wartosc}") and poprawna
    sys.exit(0 if poprawna else 1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `streamlit` · danaco-id-0220 · plik `scripts/test-aplikacji.py`
