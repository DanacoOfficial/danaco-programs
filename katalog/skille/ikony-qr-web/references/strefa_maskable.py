import sys
from PIL import Image
# Sprawdza, czy treść ikony maskable mieści się w strefie bezpiecznej (koło o średnicy 80% boku).
# Treść = piksele różne od koloru tła (lewy górny róg).
for p in sys.argv[1:]:
    im = Image.open(p).convert('RGBA'); w, h = im.size; bg = im.getpixel((0, 0)); px = im.load()
    cx, cy, r = w / 2, h / 2, 0.4 * w; maks = 0
    for y in range(h):
        for x in range(w):
            if sum(abs(a - b) for a, b in zip(px[x, y], bg)) > 30:
                maks = max(maks, ((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2) ** .5)
    print(f'{p}: najdalszy piksel treści {maks:.0f} px od środka, strefa {r:.0f} px ->', 'OK' if maks <= r else 'WYCHODZI POZA STREFE')
