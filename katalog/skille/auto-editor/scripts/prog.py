#!/usr/bin/env python3
# skill: auto-editor
# danaco-id: danaco-id-1127
# program: auto-editor
# plik: scripts/prog.py
"""Proponuje próg --edit audio:threshold dla auto-editor: między poziomem tła a mowy.

Użycie: python-dzwiek prog.py NAGRANIE
auto-editor porównuje szczyt każdej klatki ze szczytem całego pliku, dlatego skrypt liczy szczyty
w oknach 25 ms względem maksimum pliku; tło to 10. percentyl, mowa 60. percentyl, a próg to ich
średnia geometryczna. Wymaga numpy (środowisko python-dzwiek) i ffmpeg w PATH.
"""
import subprocess
import sys

import numpy as np


def main():
    if len(sys.argv) != 2:
        sys.exit("Użycie: prog.py NAGRANIE")
    surowe = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", sys.argv[1], "-ac", "1",
                             "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    probki = np.abs(np.frombuffer(surowe, np.float32))
    if probki.size == 0 or probki.max() == 0:
        sys.exit("nagranie bez dźwięku")
    okno = 400
    szczyty = probki[: probki.size // okno * okno].reshape(-1, okno).max(1) / probki.max()
    tlo, mowa = np.percentile(szczyty, 10), np.percentile(szczyty, 60)
    prog = np.sqrt(max(tlo, 1e-4) * mowa)
    print(f"tlo {tlo:.3f}, mowa {mowa:.3f} szczytu; proponowany prog {prog:.3f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `auto-editor` · danaco-id-1127 · plik `scripts/prog.py`
