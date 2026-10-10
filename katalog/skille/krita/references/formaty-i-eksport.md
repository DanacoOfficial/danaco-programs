---
skill: krita
danaco-id: danaco-id-0575
program: krita
plik: references/formaty-i-eksport.md
temat: "Formaty eksportu Krity i przygotowanie plików dla ilustratora"
---

# Formaty eksportu Krity i przygotowanie plików dla ilustratora

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz format dostawy (JPEG, TIFF, WebP, PSD, OpenRaster), zamieniasz PSD z warstwami lub PNG na plik
`.kra` dla grafika albo musisz wiedzieć, jak głębia bitowa źródła wpływa na wynik. Wszystkie wywołania idą przez
`scripts/eksport-krita.sh` (ten sam efekt co `xvfb-run -a krita WE --export --export-filename WY`, ale z kontrolą pliku).

## Spis treści

- Opcje wiersza poleceń
- Eksport do formatów dostawy
- PSD z warstwami do `.kra`
- PNG do `.kra` jako punkt startowy
- OpenRaster do wymiany z innymi programami
- Duży plik

## Opcje wiersza poleceń

| Opcja | Działanie (Krita 6.0.4) |
|---|---|
| `PLIK` | wejście: `.kra`, PNG, JPEG, TIFF, PSD, ORA, WebP i inne formaty importu |
| `--export` | wyeksportuj otwarty plik i zakończ (bez okna) |
| `--export-filename PLIK` | cel; format wynika z rozszerzenia (`.png`, `.jpg`, `.tiff`, `.webp`, `.psd`, `.kra`, `.ora`) |
| `--export-sequence` | sekwencja klatek, tylko z animowanego `.kra` |
| `--new-image PRZESTRZEŃ,GŁĘBIA,SZER,WYS` | z `--export` kończy się kodem 139 (naruszenie pamięci) |
| `--file-layer PLIK` | w trybie `--export` nie dodaje warstwy |
| `--resource-location KATALOG` | inny katalog zasobów |
| `-v`, `-h` | wersja i pomoc (też wymagają `xvfb-run`) |

Bez serwera X Krita nie startuje nawet po wersję (`Available platform plugins are: wayland, xcb.`; wtyczki offscreen nie ma),
dlatego zawsze `xvfb-run -a -s "-noreset -screen 0 1920x1080x24"`. Bez `-noreset` Krita łączy się z ekranem kilka razy i pada (xcb).

## Eksport do formatów dostawy

Zmierzone na PNG 800×600 (8 bit):

| Cel | Czas | Wynik |
|---|---|---|
| JPEG | 1,37 s | 800×600, 8 bit, 21 872 B |
| TIFF | 1,26 s | 800×600, 8 bit, 1 449 290 B |
| WebP | 1,40 s | 800×600, 13 630 B |
| KRA | 1,36 s | ZIP `application/x-krita` |
| PSD | 1,29 s | 800×600, 8 bit, 49 056 B |
| ORA | 1,38 s | ZIP z `stack.xml` i `data/layer0.png` |

Głębia wyniku odpowiada źródłu: z 8-bitowego PNG powstaje 8-bitowy TIFF, ze źródła 16-bitowego plik 16-bitowy (na stronę zmniejsz
głębię: `magick wy.png -depth 8 wy8.png`). Jakość kompresji JPEG i WebP ustawia Krita domyślnie; precyzyjną regulację zrób później
`cwebp` albo `jpegoptim` na PNG z Krity.

## PSD z warstwami do `.kra`

Krita zachowuje warstwy PSD i 16-bitową głębię (ImageMagick zapisuje PSD w 16 bitach):

```bash
magick -size 400x300 xc:'#2e7d32' \( -size 400x300 xc:none -fill 'rgba(255,255,255,0.8)' -draw 'circle 200,150 200,60' \) \
  \( -size 400x300 xc:none -fill '#c62828' -draw 'rectangle 20,20 120,80' \) warstwy.psd
$SKILL_DIR/scripts/eksport-krita.sh warstwy.psd warstwy.kra
python3 $SKILL_DIR/scripts/warstwy-kra.py warstwy.kra
```

Wynik: dwie warstwy w przestrzeni `RGBA16`, 13 plików w archiwum, 2,0 s. PSD zapisane przez `magick` mają w nazwach warstw bajty NUL, po których
Krita nie odczyta własnego pliku: użyj `scripts/napraw-kra.py` (opis w `plik-kra.md`).

## PNG do `.kra` jako punkt startowy

`scripts/eksport-krita.sh szkic.png szkic.kra` daje dokument z jedną warstwą malarską (nazwa `Tło` przy polskich ustawieniach, typ `paintlayer`),
gotowy do otwarcia w Kricie na komputerze grafika.

## OpenRaster do wymiany z innymi programami

`scripts/eksport-krita.sh warstwy.kra warstwy.ora`, potem `unzip -l warstwy.ora` pokazuje `mimetype`, `stack.xml` i `data/*.png`. ORA to otwarty format
warstw (ZIP ze `stack.xml` i PNG na warstwę), przydatny, gdy grafik pracuje w innym programie malarskim.

## Duży plik

Szablon z paczki Krity `…/grafika/krita/program/app/usr/share/krita/templates/dslr/.source/Canon_5Dmk3_5760x3840.kra` eksportuje się do JPEG 5760×3840
w 2,05 s i około 400 MB pamięci; czas rośnie wolno z rozmiarem, bo dominuje start programu (1,3 s).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita` · danaco-id-0575 · plik `references/formaty-i-eksport.md`
