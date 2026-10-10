# skill: natronrenderer
# danaco-id: danaco-id-1123
# program: NatronRenderer
# plik: scripts/zielone-testowe.py
# Syntetyczne zielone tło ze znaną maską: postać (elipsa i cienkie włosy), nierówne oświetlenie tła,
# przelanie zieleni na krawędziach. Zapisuje zielone.png, maska-prawdziwa.png i pusta-plansza.png w bieżącym katalogu.
# Wymaga numpy i Pillow: uruchamiaj przez python-dane.
# Użycie: python-dane zielone-testowe.py
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SZEROKOSC, WYSOKOSC = 1920, 1080
SKALA = 2


def main():
    los = np.random.default_rng(1)
    maska = Image.new("L", (SZEROKOSC, WYSOKOSC), 0)
    rysunek = ImageDraw.Draw(maska)
    rysunek.ellipse((330 * SKALA, 120 * SKALA, 630 * SKALA, 540 * SKALA), fill=255)
    for _ in range(60):
        x = 330 + los.integers(0, 300)
        koniec_x = x + los.integers(-60, 60)
        koniec_y = 60 + los.integers(0, 50)
        rysunek.line((x * SKALA, 140 * SKALA, koniec_x * SKALA, koniec_y * SKALA), fill=255, width=2)
    maska = maska.filter(ImageFilter.GaussianBlur(3))
    alfa = np.asarray(maska, np.float32) / 255
    yy, xx = np.mgrid[0:WYSOKOSC, 0:SZEROKOSC]
    tlo = np.stack([40 + 30 * xx / SZEROKOSC, 150 + 50 * yy / WYSOKOSC, 60 + 0 * xx], -1)
    plansza = tlo + los.normal(0, 3, (WYSOKOSC, SZEROKOSC, 3))
    postac = np.full((WYSOKOSC, SZEROKOSC, 3), (200, 150, 120), np.float32) + los.normal(0, 6, (WYSOKOSC, SZEROKOSC, 3))
    krawedz = (alfa > 0.02) & (alfa < 0.98)
    postac[..., 1] += 90 * krawedz
    obraz = postac * alfa[..., None] + (tlo + los.normal(0, 3, tlo.shape)) * (1 - alfa[..., None])
    Image.fromarray(np.clip(obraz, 0, 255).astype(np.uint8)).save("zielone.png")
    Image.fromarray(np.clip(plansza, 0, 255).astype(np.uint8)).save("pusta-plansza.png")
    Image.fromarray((alfa * 255).astype(np.uint8)).save("maska-prawdziwa.png")
    print("piksele krawędzi:", int(krawedz.sum()))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `natronrenderer` · danaco-id-1123 · plik `scripts/zielone-testowe.py`
