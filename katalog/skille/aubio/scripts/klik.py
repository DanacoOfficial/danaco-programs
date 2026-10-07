# skill: aubio
# danaco-id: danaco-id-0482
# program: aubio
# plik: scripts/klik.py
import sys

import numpy as np
import soundfile as sf

CZESTOTLIWOSC_KLIKNIECIA = 1000
CZAS_KLIKNIECIA = 0.02
GLOSNOSC_KLIKNIECIA = 0.5

if len(sys.argv) != 4:
    sys.exit("użycie: klik.py MUZYKA.wav ZNACZNIKI.txt WYJSCIE.wav (nakłada kliknięcia w podanych sekundach)")

dzwiek, czestotliwosc = sf.read(sys.argv[1], always_2d=True)
with open(sys.argv[2], encoding="utf-8") as plik:
    czasy = [float(wiersz.split()[0]) for wiersz in plik if wiersz.strip()]

dlugosc = int(CZAS_KLIKNIECIA * czestotliwosc)
okno = np.hanning(dlugosc)
fala = np.sin(2 * np.pi * CZESTOTLIWOSC_KLIKNIECIA * np.arange(dlugosc) / czestotliwosc)
klikniecie = GLOSNOSC_KLIKNIECIA * fala * okno

wynik = dzwiek.copy()
for czas in czasy:
    poczatek = int(czas * czestotliwosc)
    if poczatek + dlugosc < len(wynik):
        wynik[poczatek:poczatek + dlugosc] += klikniecie[:, None]

sf.write(sys.argv[3], np.clip(wynik, -1, 1), czestotliwosc)
print(f"{len(czasy)} kliknięć")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `aubio` · danaco-id-0482 · plik `scripts/klik.py`
