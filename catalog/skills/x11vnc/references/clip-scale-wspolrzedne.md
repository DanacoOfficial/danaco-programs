---
skill: x11vnc
danaco-id: danaco-id-0368
program: x11vnc
plik: references/clip-scale-wspolrzedne.md
temat: "Rozmiar obrazu i przeliczanie współrzędnych myszy przy -clip i -scale, z pomiarem na ekranie 800×600"
---

# Opcje -clip i -scale: rozmiar obrazu i współrzędne

## Kiedy czytać ten plik

Czytaj go, gdy klient VNC (vncdo, noVNC) ma sterować ekranem udostępnionym z `-clip` albo `-scale`: kliknięcie
trafia wtedy w inne miejsce niż na zrzucie, a rozmiar zrzutu nie odpowiada rozmiarowi ekranu. Zapisy sprawdzono
na serwerze (x11vnc 0.9.17, vncdotool 1.4.2) na ekranie Xvfb 800×600; pozycję kursora czytano `xdotool
getmouselocation`.

## Rozmiar obrazu widzianego przez klienta

| Opcje x11vnc | Zrzut `vncdo capture` |
|---|---|
| (brak) | 800 × 600 |
| `-clip 400x300+100+100` | 400 × 300 |
| `-scale 0.5` | 400 × 300 |
| `-scale 3/4` | 600 × 450 |
| `-clip 400x300+100+100 -scale 0.5` | 200 × 150 |

Wycinek `-clip` jest brany z prawdziwego ekranu, a skala stosowana do wycinka.

## Współrzędne myszy

Dla polecenia `vncdo ... move 50 40` prawdziwa pozycja kursora na ekranie X wynosi:

| Opcje x11vnc | Pozycja na ekranie X |
|---|---|
| (brak) | (50, 40) |
| `-clip 400x300+100+100` | (150, 140) |
| `-scale 0.5` | (100, 80) |
| `-clip 400x300+100+100 -scale 0.5` | (200, 180) |

Wzór: `x_ekranu = x_klienta / skala + przesunięcie_clip_x`, analogicznie dla `y`. Współrzędne na zrzucie klienta są
więc zawsze współrzędnymi widoku, nie ekranu X; plan klików opracuj na zrzucie z tego samego serwera (z tymi
samymi opcjami), a nie na zrzucie całego ekranu.

## Wnioski dla pokazu

- Pokaz jednego okna (`-clip` + `-viewonly`, patrz `references/opcje-pokazu-i-wydajnosci.md`): klient widzi tylko
  wycinek, a współrzędne są liczone od jego lewego górnego rogu.
- Skala poniżej 1 zmniejsza ruch sieciowy, ale każdy piksel zrzutu odpowiada kilku pikselom ekranu, więc klik
  w małe elementy staje się niedokładny (przy skali 0,5 krok klienta to 2 piksele ekranu).
- Skrypt testujący klikanie uruchamiaj na serwerze bez `-scale` i bez `-clip`; opcje dodawaj dopiero do pokazu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `x11vnc` · danaco-id-0368 · plik `references/clip-scale-wspolrzedne.md`
