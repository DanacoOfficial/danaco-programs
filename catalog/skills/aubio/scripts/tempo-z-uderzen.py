# skill: aubio
# danaco-id: danaco-id-0482
# program: aubio
# plik: scripts/tempo-z-uderzen.py
import statistics
import sys

MINIMALNA_LICZBA_UDERZEN = 3

if len(sys.argv) != 2:
    sys.exit("użycie: tempo-z-uderzen.py UDERZENIA.txt (wynik aubio beat, czas w sekundach w pierwszej kolumnie)")

with open(sys.argv[1], encoding="utf-8") as plik:
    czasy = [float(wiersz.split()[0]) for wiersz in plik if wiersz.strip()]

if len(czasy) < MINIMALNA_LICZBA_UDERZEN:
    sys.exit(f"za mało uderzeń do oceny tempa: {len(czasy)}, potrzeba co najmniej {MINIMALNA_LICZBA_UDERZEN}")

odstepy = [nastepny - poprzedni for poprzedni, nastepny in zip(czasy, czasy[1:])]
mediana = statistics.median(odstepy)
if mediana <= 0:
    sys.exit("znaczniki czasu nie rosną: sprawdź plik z uderzeniami")

tempo = 60 / mediana
najkrotszy_odstep = min(odstepy)
najdluzszy_odstep = max(odstepy)
print(f"uderzenia: {len(czasy)}")
print(f"mediana odstępu: {mediana:.3f} s")
print(f"rozrzut odstępów: od {najkrotszy_odstep:.3f} s do {najdluzszy_odstep:.3f} s")
print(f"tempo: {tempo:.1f} BPM")
print(f"sprawdź pomyłkę o czynnik 2: {tempo / 2:.1f} lub {tempo * 2:.1f} BPM")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `aubio` · danaco-id-0482 · plik `scripts/tempo-z-uderzen.py`
