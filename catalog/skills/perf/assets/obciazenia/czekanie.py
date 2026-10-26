# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: assets/obciazenia/czekanie.py
import sys
import time
from concurrent.futures import ThreadPoolExecutor


def pobierz_kurs():
    time.sleep(0.05)
    return 4.3


def main():
    liczba = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    rownolegle = len(sys.argv) > 2 and sys.argv[2] == "rownolegle"
    if rownolegle:
        with ThreadPoolExecutor(max_workers=10) as pula:
            kursy = list(pula.map(lambda _: pobierz_kurs(), range(liczba)))
    else:
        kursy = [pobierz_kurs() for _ in range(liczba)]
    print("rownolegle" if rownolegle else "po kolei", sum(kursy) * sum(range(20000)))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `assets/obciazenia/czekanie.py`
