---
skill: reg-cli
danaco-id: danaco-id-1052
program: reg-cli
plik: references/miary-i-wygladzanie.md
temat: "Miary AE, SSIM, PHASH, pułapka wygładzania krawędzi i dwa rodzaje progów"
---

# Miary podobieństwa i pułapka wygładzania krawędzi

Kiedy czytać ten plik: gdy potrzebna jest liczba różnicy zamiast samego pass/fail albo gdy drobna zmiana kształtu (promień, grubość, przesunięcie o 1 px) nie została wykryta przez `reg-cli`.

## Wygładzanie krawędzi

`reg-cli` (pixelmatch) i `toHaveScreenshot` w Playwright pomijają piksele wygładzania krawędzi.
Skutek zmierzony 02.10.2026: zmiana promienia przycisku z 6 na 8 px była niewidoczna w zrzucie
sekcji i całej strony, a widoczna (6 px różnicy) dopiero w zrzucie samego przycisku. `odiff` bez
`--antialiasing` policzył 159 px różnicy, z tą opcją obrazy wyszły identyczne; `magick compare
-metric AE` policzył 216 px. Dlatego dla komponentów marki rób zrzuty elementów, a katalogi
porównuj `scripts/porownaj-katalogi.sh --scisle`, który zgłasza pliki „bez zmian" wg `reg-cli`,
w których `odiff` bez pomijania wygładzania znajduje różnice (wpis `[subtelna]`).

Skrypt dla każdego zmienionego pliku podaje liczbę i odsetek pikseli oraz zakres wierszy zmiany, a
rodzaj różnicy rozstrzyga drugim przebiegiem `odiff --antialiasing`: gdy ten przebieg nie widzi różnic,
zmiana to tylko wygładzanie krawędzi, w przeciwnym razie realna zmiana treści lub układu.

## Miary liczbowe

```bash
magick compare -metric AE a.png b.png null:      # liczba różnych pikseli (ostro)
magick compare -metric SSIM a.png b.png null:    # percepcyjne; w ImageMagick 7.1.2 wypisuje ODLEGŁOŚĆ: 0 = identyczne
magick compare -metric PHASH a.png b.png null:   # odporne na drobne przesunięcia; 0 = identyczne
odiff a.png b.png roznica.png --parsable-stdout --output-diff-lines   # px;%;wiersze zmiany
```

Pomiar 02.10.2026 (karty przed i po zmianie promienia): AE 216 (0,08 %), SSIM 0,000496, PHASH 0,146;
obraz porównany sam ze sobą daje 0 we wszystkich miarach. Wartość w nawiasie `magick compare` to
wartość znormalizowana. Dla zdjęć i renderów (szum, kompresja) stosuj SSIM albo PHASH z progiem;
dla interfejsu — piksele z progiem 0 na zrzutach elementów.

## Dwa progi to dwa pytania

| Parametr | Narzędzie | Znaczenie | Ustawienie |
|---|---|---|---|
| czułość piksela | Playwright `threshold` (0–1, domyślnie 0,2), `reg-cli -M`, `odiff -t` | jak bardzo kolor piksela musi się różnić, by liczył się jako zmieniony | 0,1–0,2 (szum kolorów i kompresji) |
| ile pikseli wolno | Playwright `maxDiffPixels` i `maxDiffPixelRatio`, `reg-cli -T` i `-S`, Backstop `misMatchThreshold` (%) | ile zmienionych pikseli toleruje test | komponenty i marka: 0; strony z treścią: 0,1–1 %; nigdy powyżej 5 % bez decyzji |
| wymiary | Backstop `requireSameDimensions`, `odiff --fail-on-layout` | zmiana wysokości lub szerokości jest błędem | włączone dla stron |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reg-cli` · danaco-id-1052 · plik `references/miary-i-wygladzanie.md`
