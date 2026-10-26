# skill: python-lektor-chatterbox | danaco-id: danaco-id-0522 | program: python-lektor-chatterbox | plik: scripts/znak-wodny.py
"""Sprawdza znak wodny Perth, który Chatterbox wstawia do każdego nagrania.

Użycie: python-lektor-chatterbox znak-wodny.py PLIK.wav [PLIK.wav …]
Wypisuje dla każdego pliku wartość detektora: 1.0 — nagranie z Chatterbox, 0.0 — brak znaku.

Plik jest wczytywany w oryginalnej częstotliwości próbkowania (librosa.load z sr=None) i ta wartość
trafia do detektora. Skrypt tylko czyta nagrania i niczego nie zapisuje.

Detektor pochodzi z biblioteki resemble-perth, instalowanej razem z Chatterbox w środowisku
python-lektor-chatterbox. Każdy plik daje jeden wiersz: ścieżka i wartość detektora po spacji.
"""
import sys

import librosa
import perth

detektor = perth.PerthImplicitWatermarker()
for plik in sys.argv[1:]:
    dzwiek, sr = librosa.load(plik, sr=None)
    print(plik, detektor.get_watermark(dzwiek, sample_rate=sr))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
