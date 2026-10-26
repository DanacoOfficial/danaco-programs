#!/usr/bin/env python3
# skill: acestep-ace-synth
# danaco-id: danaco-id-0477
# program: acestep-ace-synth
# plik: scripts/roznica.py
"""Poziom różnicy dwóch nagrań w odcinkach czasu (dB względem oryginału): -30 dB i niżej bez zmian, powyżej -15 dB nowa treść."""Poziom różnicy dwóch nagrań w odcinkach czasu, w dB względem oryginału.

Użycie: python-dzwiek roznica.py ORYGINAL.wav NOWY.wav [a-b …]   (domyślnie 0-4 6-9 11-14)
Ok. -30 dB i niżej: fragment praktycznie niezmieniony; powyżej -15 dB: fragment wygenerowany na nowo.
Służy do kontroli repaint (zmieniony tylko zaznaczony odcinek) i cover.
"""Poziom różnicy dwóch nagrań w odcinkach czasu (dB względem oryginału): -30 dB i niżej bez zmian, powyżej -15 dB nowa treść."""
import sys

import numpy as np
import soundfile as sf


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: roznica.py ORYGINAL.wav NOWY.wav [a-b …]")
    oryginal, czestotliwosc = sf.read(sys.argv[1])
    nowy, _ = sf.read(sys.argv[2])
    n = min(len(oryginal), len(nowy))
    roznica = nowy[:n] - oryginal[:n]
    for zakres in sys.argv[3:] or ["0-4", "6-9", "11-14"]:
        a, b = (float(v) for v in zakres.split("-"))
        i, j = int(a * czestotliwosc), int(b * czestotliwosc)
        poziom = np.sqrt((roznica[i:j] ** 2).mean()) / np.sqrt((oryginal[i:j] ** 2).mean())
        print(f"{zakres} s: {20 * np.log10(max(poziom, 1e-12)):.1f} dB")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-synth` · danaco-id-0477 · plik `scripts/roznica.py`
