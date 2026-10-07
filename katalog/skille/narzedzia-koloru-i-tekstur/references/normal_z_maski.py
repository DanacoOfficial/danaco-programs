"""Mapa normalnych (OpenGL, +Y w górę) z maski/wysokości: tłoczenie logo bez sieci neuronowej.
Użycie: python-kolor normal_z_maski.py maska.png normal.png [promien_rozmycia_px=4] [sila=6]
Biel = wypukłe. Dla DirectX (np. Unreal) odwróć kanał G: magick normal.png -channel G -negate dx.png"""
import sys, numpy as np
from PIL import Image, ImageFilter
we, wy = sys.argv[1], sys.argv[2]
r = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
sila = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
h = Image.open(we).convert("L").filter(ImageFilter.GaussianBlur(r))   # łagodne zbocze tłoczenia
h = np.asarray(h, dtype=np.float32) / 255.0
gy, gx = np.gradient(h)
nx, ny, nz = -gx * sila, gy * sila, np.ones_like(h)                   # +Y w górę (OpenGL/Blender)
d = np.sqrt(nx * nx + ny * ny + nz * nz)
n = np.stack([nx / d, ny / d, nz / d], -1)
Image.fromarray(((n * 0.5 + 0.5) * 255).round().astype(np.uint8)).save(wy)
print(wy, "zbocze", r, "px, siła", sila)
