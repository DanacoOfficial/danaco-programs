# skill: deepbump
# danaco-id: danaco-id-0013
# program: deepbump
# plik: scripts/statystyka.py
import argparse

import imageio.v3 as iio
import numpy as np

parser = argparse.ArgumentParser(
    description="Kontrola mapy normalnych: wymiary, liczba kanałów, średnia i odchylenie kanałów na prostokącie "
    "tła (płaska normalna to 128,128,255 z odchyleniem 0) oraz średni błąd kątowy względem mapy wzorcowej.")
parser.add_argument("mapa", help="mapa normalnych PNG")
parser.add_argument("--tlo", help="prostokąt tła x,y,szer,wys do pomiaru szumu", default=None)
parser.add_argument("--wzor", help="mapa wzorcowa tej samej wielkości do błędu kątowego", default=None)
args = parser.parse_args()


def wektory(obraz):
    v = obraz[..., :3].astype(np.float64) / 255.0 * 2.0 - 1.0
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


mapa = iio.imread(args.mapa)
print(f"wymiary {mapa.shape[1]}x{mapa.shape[0]}, kanaly {mapa.shape[2] if mapa.ndim == 3 else 1}")
if args.tlo:
    x, y, w, h = (int(v) for v in args.tlo.split(","))
    fragment = mapa[y:y + h, x:x + w, :3].reshape(-1, 3).astype(np.float64)
    srednia = ", ".join(f"{v:.0f}" for v in fragment.mean(axis=0))
    print(f"tlo: srednia {srednia}, odchylenie {fragment.std(axis=0).max():.2f}")
if args.wzor:
    wzor = iio.imread(args.wzor)
    kat = np.degrees(np.arccos(np.clip((wektory(mapa) * wektory(wzor)).sum(axis=-1), -1.0, 1.0)))
    print(f"blad katowy wzgledem wzoru: {kat.mean():.1f} st.")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `deepbump` · danaco-id-0013 · plik `scripts/statystyka.py`
