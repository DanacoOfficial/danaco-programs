# skill: deepbump
# danaco-id: danaco-id-0013
# program: deepbump
# plik: scripts/normal-z-maski.py
import argparse

import imageio.v3 as iio
import numpy as np
from scipy.ndimage import gaussian_filter

parser = argparse.ArgumentParser(
    description="Mapa normalnych OpenGL (+Y w górę, jak w Blenderze) z maski albo mapy wysokości, bez sieci "
    "neuronowej: biel = wypukłe. Do tłoczenia logo i tekstu, gdzie DeepBump zostawia szum kafli na tle.")
parser.add_argument("wejscie", help="maska lub mapa wysokości (PNG, JPEG; kolor zamieniany na jasność)")
parser.add_argument("wyjscie", help="mapa normalnych PNG RGB")
parser.add_argument("--zbocze", type=float, default=4.0, help="rozmycie krawędzi w pikselach (szerokość zbocza)")
parser.add_argument("--sila", type=float, default=6.0, help="głębokość tłoczenia")
args = parser.parse_args()

obraz = iio.imread(args.wejscie).astype(np.float32)
if obraz.ndim == 3:
    obraz = obraz[..., :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
wysokosc = gaussian_filter(obraz / (65535.0 if obraz.max() > 255 else 255.0), args.zbocze)
gy, gx = np.gradient(wysokosc)
nx, ny, nz = -gx * args.sila, gy * args.sila, np.ones_like(wysokosc)
dlugosc = np.sqrt(nx * nx + ny * ny + nz * nz)
normalne = np.stack([nx / dlugosc, ny / dlugosc, nz / dlugosc], axis=-1)
iio.imwrite(args.wyjscie, ((normalne * 0.5 + 0.5) * 255).round().astype(np.uint8))
print(f"{args.wyjscie}: zbocze {args.zbocze} px, siła {args.sila}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `deepbump` · danaco-id-0013 · plik `scripts/normal-z-maski.py`
