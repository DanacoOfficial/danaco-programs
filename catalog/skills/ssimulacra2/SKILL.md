---
name: ssimulacra2
description: "Mierzy percepcyjną jakość obrazu względem wzorca jedną liczbą (SSIMULACRA 2 z libjxl 0.12.0): 100 identyczny, 90 wizualnie bezstratny, 80 nie do odróżnienia obok siebie, 70 wysoka jakość, 50 średnia, wartości ujemne silne zniekształcenie; uwzględnia kanał alfa. Używaj zawsze, gdy trzeba liczbowo sprawdzić skutek kompresji, skalowania lub konwersji formatu bez oglądania każdego pliku: kontrola jakości w skrypcie publikacji, dobór najniższej jakości JPEG, WebP, AVIF lub JPEG XL do progu, porównanie koderów przy równej jakości, kontrola PNG po pngquant, także gdy zlecenie mówi tylko „czy to nadal dobrze wygląda” albo „sprawdź jakość po kompresji”. Mapę miejsc różnic i najgorszy lokalny błąd daje butteraugli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0994
  program: "ssimulacra2"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "libjxl 0.12.0"
---

# ssimulacra2

Metryka pełnego odniesienia z projektu JPEG XL: porównuje obraz testowany ze wzorcem w przestrzeni
percepcyjnej (XYB, wiele skal, SSIM i mapy artefaktów krawędziowych) i zwraca jedną liczbę na skali
dopasowanej do ocen ludzi. Jest najprostszą metryką do ustawienia progu w skrypcie: wyżej = lepiej,
100 = matematycznie bezstratnie.

## Kiedy `ssimulacra2`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| jedna liczba „jak dobrze wygląda” do progu akceptacji | `ssimulacra2` |
| gdzie dokładnie jest błąd, najgorszy lokalny artefakt | `butteraugli --distmap` |
| identyczność pikseli (bezstratność) | `magick compare -metric AE` = 0 (szybciej i dokładniej) |
| klasyczne SSIM, PSNR | `ffmpeg9 -lavfi ssim`/`psnr`; `magick compare -metric SSIM` w IM 7.1.2 zwraca odległość, nie SSIM |
| estetyka obrazu bez wzorca | `ocena-estetyki` |
| jakość wideo | `ffmpeg9` z filtrem `libvmaf`, nie ta metryka |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `ssimulacra2` (`/danaco-nexus/danaco-programs/bin/ssimulacra2` → `/danaco-nexus/danaco-programs/graphics/libjxl/program/ssimulacra2`) |
| wersja | libjxl 0.12.0 (program nie ma `--version`) |
| wejście | PNG, JPEG, PPM/PFM, GIF i inne formaty czytane przez libjxl (także APNG); JPEG XL jest czytany wprost |
| wyjście | jedna liczba na stdout; błąd → komunikat i kod 1 |

```bash
ssimulacra2 wzorzec.png testowany.jpg
```

Program nie ma opcji. Bez argumentów albo z `--help` wypisuje składnię i skalę (to cała pomoc).

## Skala

Według autora metryki (tekst pomocy programu) i kalibracji na serwerze:

| Wynik | Znaczenie | Odpowiednik |
|---|---|---|
| 100 | matematycznie bezstratnie | — |
| ≥ 90 | wizualnie bezstratnie (nie do odróżnienia przy przełączaniu obrazów w skali 1:1) | `cjxl -d 0.5`, JPEG q95 4:4:4 |
| 85 | doskonała (nie do odróżnienia w teście „flip”) | `cjxl -d 1`, JPEG q90 4:4:4 |
| 80 | bardzo wysoka (nie do odróżnienia obok siebie w skali 1:1) | `cjxl -d 1.5`, JPEG q85 4:2:2 |
| 70 | wysoka (artefakty trudno zauważyć bez porównania) | `cjxl -d 2.5`, JPEG q70 |
| 50 | średnia | `cjxl -d 5`, JPEG q35 |
| 30 / 10 | niska / bardzo niska | JPEG q20 / q14 |
| < 0 | silne zniekształcenie | — |

Progi produkcyjne Danaco (sprawdzone na zdjęciach `podglad` 2026-10-10): **≥ 85** zdjęcia marki,
produktowe i hero; **≥ 80** zdjęcia w treści strony; **≥ 70** miniatury i tła; **≥ 90** grafika UI
i logo po kwantyzacji palety (tam łatwo osiągalne: pngquant dał 92,1). Pełna tabela pomiarów
i zależność od butteraugli: `references/threshold-calibration.md`.

## Zasady

1. **Kolejność argumentów:** najpierw wzorzec, potem obraz testowany. Metryka nie jest symetryczna
   (78,10 wobec 78,91 po zamianie).
2. **Te same wymiary.** Inne wymiary kończą się `Image size mismatch.` i kodem 1. Wariant skalowany
   porównuj z wzorcem przeskalowanym tym samym filtrem, a nie z oryginałem.
3. **Wzorzec nie może być JPEG-iem tej samej siatki bloków.** Gdy wzorcem jest zdekodowany JPEG,
   a wariant to ponowne kodowanie JPEG tych samych wymiarów, kodery z podobną tablicą kwantyzacji
   dostają zawyżone oceny (magick q85: 89,9 na oryginale, 82,1 na wzorcu zmniejszonym do 75%).
   Do porównań koderów bierz źródło bezstratne albo wzorzec przeskalowany.
4. **Kanał alfa jest uwzględniany**, a kolor pikseli całkowicie przezroczystych — pomijany (zmiana
   koloru pod alfą 0: wynik 100; zmiana samej przezroczystości o 40%: −29,9). Dlatego PNG po
   `pngquant` mierz wprost, bez spłaszczania na tło.
5. **Jedna liczba na cały obraz.** Mały, ostry artefakt (np. na tekście) może zniknąć w średniej.
   Przy grafice z tekstem dołóż `butteraugli` (maksimum lokalne) albo obejrzyj mapę różnic.
6. **Metryka ocenia zgodność ze wzorcem, nie estetykę** — odszumiony albo wyostrzony obraz dostanie
   niższy wynik, choć może wyglądać lepiej.
7. **W powłoce z polskim locale** liczby z kropką nie przejdą przez `printf %f`; porównuj w `awk`
   albo ustaw `LC_ALL=C` (skrypty paczki to robią).

## Przepisy

### 1. Kontrola zerowa przed użyciem w automacie

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg wzorzec.png
ssimulacra2 wzorzec.png wzorzec.png
ssimulacra2 wzorzec.png zdjecie.jpg
# oczekiwane: 100.00000000
```

Drugi wiersz też daje 100: PNG zdekodowany z JPEG-a ma te same piksele, czyli porównujesz piksele,
nie pliki.

### 2. Krzywa jakości kodera na prawdziwym zdjęciu

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
for q in 60 75 90; do
  mozjpeg-cjpeg -quality "$q" -outfile "q$q.jpg" wzorzec.png
  echo "q$q $(stat -c%s q$q.jpg) $(ssimulacra2 wzorzec.png q$q.jpg)"
done | tee krzywa.txt
awk 'NR>1 && $3<=p {zle=1} {p=$3} END{if (!zle) print "rosnie-z-jakoscia"}' krzywa.txt
# oczekiwane: rosnie-z-jakoscia
```

### 3. Kontrola jakości w skrypcie publikacji

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg -resize 75% wzorzec.png
mozjpeg-cjpeg -quality 50 -outfile slaby.jpg wzorzec.png
mozjpeg-cjpeg -quality 92 -outfile dobry.jpg wzorzec.png
"$SKILL_DIR/scripts/kontrola.sh" 80 wzorzec.png dobry.jpg slaby.jpg || echo "kod=$?"
# oczekiwane: OK dobry.jpg
# oczekiwane: ODRZUCONE slaby.jpg
# oczekiwane: kod=1
```

### 4. Różne wymiary: porównuj w skali wariantu

```bash przepis
cp /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
magick zdjecie.jpg wzorzec.png
magick zdjecie.jpg -resize 50% -quality 80 miniatura.jpg
ssimulacra2 wzorzec.png miniatura.jpg 2>&1 || true
magick wzorzec.png -resize 50% wzorzec-50.png
echo "w-skali-miniatury: $(ssimulacra2 wzorzec-50.png miniatura.jpg)"
# oczekiwane: Image size mismatch.
# oczekiwane: w-skali-miniatury:
```

### 5. PNG z przezroczystością po pngquant

```bash przepis
magick -size 400x400 radial-gradient:'#e0662a'-none -fill '#1a2b6dc0' -draw 'roundrectangle 80,80 320,320 30,30' logo.png
pngquant --force --output logo-min.png -- logo.png
magick logo.png -channel A -evaluate multiply 0.6 +channel polprzezroczysty.png
"$SKILL_DIR/scripts/porownaj.sh" logo.png logo-min.png polprzezroczysty.png
# oczekiwane: logo-min.png
# oczekiwane: polprzezroczysty.png
```

`logo-min.png` dostaje około 92 mimo zmienionych kolorów pod przezroczystością, a zmiana samej
alfy daje wynik ujemny.

## Wydajność

Pomiary 2026-10-10 (danaco-nexus, serwer obciążony): obraz 480×640 — 0,06 s; 1920×2560 (4,9 MP)
— 1,45 s (`butteraugli` na tej samej parze 3,2 s). Czas rośnie liniowo z liczbą pikseli. W pętli
po setkach plików uruchamiaj kilka procesów naraz z `nice -n 10`.

## Pliki paczki

- `scripts/kontrola.sh` — uruchom jako kontrolę jakości w skrypcie (próg, wzorzec, warianty; kod 1 przy
  odrzuceniu, 2 przy błędzie pomiaru).
- `scripts/porownaj.sh` — uruchom, gdy porównujesz kilka wariantów: tabela rozmiaru, ssimulacra2,
  butteraugli i 3-normy.
- `references/threshold-calibration.md` — czytaj przy ustalaniu progu dla nowego rodzaju materiału:
  pomiary JPEG mozjpeg i magick na siedmiu zdjęciach, zależność ssimulacra2 od butteraugli.
- `references/encoder-comparison.md` — gdy wybierasz koder lub format zdjęć według rozmiaru przy tej samej jakości (tabela pomiaru i wnioski).
- `scripts/rozmiar-przy-rownej-jakosci.py` — powtórzenie pomiaru z tabeli na własnych zdjęciach: `PROG obraz.png ...`, bisekcja jakości dla sześciu koderów.

## Powiązane programy

`butteraugli` (lokalny błąd i mapa różnic), `mozjpeg-cjpeg`, `jpegoptim`, `caesiumclt`, `pngquant`,
`cjpegli`, `cjxl`, `avifenc`, `cwebp` (kodery, których wynik się mierzy), `magick` (przygotowanie
wzorca), `ocena-estetyki` (ocena bez wzorca).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ssimulacra2` · danaco-id-0994 · plik `SKILL.md`
