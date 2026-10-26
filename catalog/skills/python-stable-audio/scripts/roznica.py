# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/roznica.py
"""Poziom różnicy dwóch nagrań w odcinkach czasu, w dB względem oryginału.

Użycie: python-dzwiek roznica.py ORYGINAL.wav NOWY.wav [a-b ...]   (domyślnie 0-2 2-4 4-6)
Około -30 dB i niżej: odcinek praktycznie niezmieniony; powyżej -15 dB: odcinek wygenerowany na nowo.
Służy do kontroli wypełnienia i przedłużenia (zmieniony tylko zaznaczony odcinek) oraz siły restylizacji."""
import sys

import numpy as np
import soundfile as sf


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: roznica.py ORYGINAL.wav NOWY.wav [a-b ...]")
    oryginal, czestotliwosc = sf.read(sys.argv[1])
    nowy, _ = sf.read(sys.argv[2])
    n = min(len(oryginal), len(nowy))
    roznica = nowy[:n] - oryginal[:n]
    for zakres in sys.argv[3:] or ["0-2", "2-4", "4-6"]:
        a, b = (float(v) for v in zakres.split("-"))
        i, j = int(a * czestotliwosc), min(int(b * czestotliwosc), n)
        poziom = np.sqrt((roznica[i:j] ** 2).mean()) / (np.sqrt((oryginal[i:j] ** 2).mean()) + 1e-12)
        print(f"{zakres} s: {20 * np.log10(max(poziom, 1e-12)):.1f} dB")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/roznica.py`
