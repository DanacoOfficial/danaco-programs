# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/obrazy-probne.py
"""Obrazy próbne do wzorów paczki: ul.png (1850 x 1300) i p1.png-p3.png (1900 x 1520) w 300 dpi.

Uruchom interpreterem python-druk w katalogu składu: python-druk obrazy-probne.py
Wymiary dobrano pod ramki wzorów: piksele >= milimetry x 11,8 daje co najmniej 300 ppi."""
import random

from PIL import Image, ImageDraw


def kola(nazwa: str, szer: int, wys: int, tlo: tuple, kolory: list, ziarno: int) -> None:
    random.seed(ziarno)
    obraz = Image.new("RGB", (szer, wys), tlo)
    rysunek = ImageDraw.Draw(obraz)
    for _ in range(7):
        kolor = random.choice(kolory)
        x, y = random.randint(0, szer), random.randint(wys // 4, wys)
        r = random.randint(wys // 8, wys // 3)
        rysunek.ellipse((x - r, y - r, x + r, y + r), fill=kolor)
    obraz.save(nazwa, dpi=(300, 300))


kola("ul.png", 1850, 1300, (30, 60, 110), [(240, 180, 40), (250, 240, 225), (200, 80, 60)], 1)
kola("p1.png", 1900, 1520, (235, 225, 205), [(200, 80, 60), (60, 90, 140)], 11)
kola("p2.png", 1900, 1520, (60, 90, 140), [(235, 225, 205), (240, 180, 40)], 12)
kola("p3.png", 1900, 1520, (200, 80, 60), [(250, 240, 225), (40, 50, 80)], 13)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/obrazy-probne.py`
