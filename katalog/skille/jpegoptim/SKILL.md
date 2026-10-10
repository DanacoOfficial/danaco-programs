---
name: jpegoptim
description: "Optymalizuje istniejące pliki JPEG bez zmiany formatu (jpegoptim 1.4.7): bezstratnie (tablice Huffmana, zapis progresywny), ze stratą do maksymalnej jakości -m albo docelowego rozmiaru -S, z usuwaniem EXIF, GPS, IPTC i XMP oraz raportem CSV; pracuje w miejscu albo do katalogu -d. Używaj zawsze, gdy zlecenie dotyczy gotowych zdjęć JPEG: „zmniejsz zdjęcia na stronę”, „skompresuj JPG do 200 KB”, „usuń EXIF i lokalizację GPS przed publikacją”, „sprawdź, czy paczka zdjęć od klienta nie jest uszkodzona”. Nowy JPEG z PNG koduj mozjpeg-cjpeg albo cjpegli, obroty bez strat rób mozjpeg-jpegtran, a wsady wielu formatów z konwersją — caesiumclt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0973"
  program: "jpegoptim"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "1.4.7"
---

# jpegoptim

Optymalizator gotowych plików JPEG. Bez opcji jakości działa bezstratnie: przebudowuje tablice
Huffmana i usuwa wskazane metadane, piksele się nie zmieniają. Z `-m N` albo `-S rozmiar` koduje
obraz ponownie z niższą jakością. **Domyślnie nadpisuje oryginały** (przez plik tymczasowy i `rename`
w tym samym katalogu); z `-d KATALOG` zapisuje obok.

## Kiedy `jpegoptim`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zdjęcia JPEG na stronę: limit jakości, usunięcie metadanych, praca w miejscu | `jpegoptim -m80 -f --strip-all --keep-icc` |
| twardy limit rozmiaru pliku (CMS, załącznik) | `jpegoptim -S200` |
| kontrola paczki od klienta (uszkodzone pliki) | `jpegoptim -n --nofix -b` |
| obrót, kadr, utrwalenie orientacji bez straty | `mozjpeg-jpegtran` |
| nowy JPEG z PNG, renderu, RAW po obróbce | `mozjpeg-cjpeg`, `cjpegli` |
| katalog JPEG/PNG/WebP z konwersją formatu i skalowaniem, wielowątkowo | `caesiumclt` |
| najmniejszy plik, format dowolny | `avifenc`, `cjxl`, `cwebp` |
| dopisanie praw autorskich, edycja EXIF | `exiftool` (jpegoptim metadane tylko zachowuje albo usuwa) |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `jpegoptim` (`/danaco-nexus/danaco-programs/bin/jpegoptim` → `/usr/bin/jpegoptim`, pakiet `jpegoptim` 1.4.7-1build1) |
| wersja | `jpegoptim --version` → `jpegoptim v1.4.7 x86_64-pc-linux-gnu (Dec 15 2025)`, libjpeg-turbo |
| tryb | CPU, jeden proces bez wątków (wersja 1.4.7 nie ma `-w`), bez okna |

```bash
jpegoptim [opcje] plik.jpg...
jpegoptim -f -m80 --strip-all --keep-icc --all-progressive -d web zdjecia/*.jpg
```

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| (bez `-m`/`-S`) | tryb bezstratny |
| `-m N`, `--max=N` | maksymalna jakość 0–100; plik o niższej jakości przechodzi tylko optymalizację bezstratną |
| `-S N`, `-S N%`, `--size=` | docelowy rozmiar w KB albo w procentach oryginału (wynik bywa kilka procent powyżej) |
| `-T N`, `--threshold=N` | zachowaj stary plik, gdy zysk < N% |
| `-f`, `--force` | zapisz zawsze, także bez zysku — konieczne do pewnego usuwania metadanych |
| `-n`, `--noaction` | tylko raport, bez zapisu |
| `-d KAT`, `-o` | katalog wyniku (musi istnieć); `-o` nadpisuje pliki już w nim leżące |
| `-p`, `-P` | zachowaj datę modyfikacji / uprawnienia |
| `-s`, `--strip-all`; `--strip-exif/-icc/-iptc/-xmp/-com` | usuń wszystkie albo wybrane znaczniki |
| `--keep-icc`, `--keep-exif`, … | zachowaj wybrany typ mimo `--strip-all` |
| `--all-progressive`, `--all-normal` | wymuś zapis progresywny / sekwencyjny |
| `--stdin`, `--stdout` | strumienie; w 1.4.7 wymagają argumentu-zaślepki `-` |
| `--nofix` | nie „naprawiaj” uszkodzonych plików — zgłoś je jako błąd |
| `-b`, `--csv`; `-t`; `-q`; `-v` | raport CSV, podsumowanie, cisza, szczegóły |

Wiersz wyniku: `plik WxH 24bit P Exif ICC JFIF [OK] przed --> po bytes (procent%), optimized|skipped`
(`P` — progresywny, `N` — sekwencyjny). Kody wyjścia i pełna tabela typowych błędów:
`references/kody-i-bledy.md`.

## Zasady

1. **Pracuj na kopii albo z `-d`.** Program nie robi kopii oryginału, a tryb stratny jest nieodwracalny.
2. **`-d` daje niekompletny katalog.** Pliki ze statusem `skipped` nie trafiają do katalogu wyniku:
   z 60 zdjęć `podglad` w trybie bezstratnym zapisało się 8. Dodaj `-f`, gdy katalog ma być pełny.
3. **Metadane usuwaj z `-f`.** Bez zysku plik jest „skipped”, więc `--strip-all` nic nie zmienia —
   GPS i autor zostają (przepis 2). Wynik zawsze sprawdź `exiftool`.
4. **Zachowuj ICC** (`--keep-icc`), chyba że wiesz, że zdjęcie jest w sRGB — Adobe RGB bez profilu
   traci nasycenie (próba: średnie nasycenie HSL 45,5 → 29,7).
5. **Orientacja znika razem z EXIF.** Zdjęcie z telefonu z tagiem `Orientation` po `--strip-all`
   wyświetli się bokiem. Najpierw obróć piksele `mozjpeg-jpegtran -rotate … -perfect`, potem usuń metadane.
6. **Najpierw wymiary, potem jakość.** Zmniejszenie 1920 px → 1200 px dało więcej niż `-m80`
   (577 KB → 178 KB łącznie z `-m80`, sam `-m80` 499 KB).
7. **Jakość dobieraj metryką.** `-m` to skala libjpeg, a różnica, którą widać, zależy od zdjęcia.
   `scripts/dobierz-max.sh` schodzi od `-m95` i zatrzymuje się na progu ssimulacra2.
8. **Brak pliku nie zmienia kodu wyjścia** (`file not found`, kod 0) — w skryptach kontroluj stderr.

## Przepisy

Zdjęcie testowe: `a-53lXH3huw.jpg` (640×480, jakość 86, profil sRGB) z `zasoby/zdjecia/unsplash-lite/podglad`.

### 1. Limit jakości do katalogu wyniku i kontrola jakości

```bash przepis
set -eo pipefail
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
mkdir -p web
jpegoptim -f -m80 --strip-all --keep-icc -d web zdjecie.jpg
magick zdjecie.jpg wzorzec.png
echo "ssimulacra2=$(ssimulacra2 wzorzec.png web/zdjecie.jpg)"
# oczekiwane: optimized
# oczekiwane: ssimulacra2=
```

Wynik próby: 63 484 → 57 266 B (−10%), ssimulacra2 ≈ 84 (bardzo wysoka jakość).

### 2. Usuwanie GPS i autora: pułapka „skipped”

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
exiftool -q -overwrite_original -Artist='Jan Kowalski' -GPSLatitude=52.2 -GPSLatitudeRef=N z.jpg
cp z.jpg bez-f.jpg; cp z.jpg z-f.jpg
jpegoptim --strip-all --keep-icc bez-f.jpg
echo "bez -f: $(exiftool -s3 -Artist bez-f.jpg)"
jpegoptim -f --strip-all --keep-icc z-f.jpg
echo "z -f: [$(exiftool -s3 -Artist -GPSLatitude z-f.jpg)] profil: $(exiftool -s3 -ProfileDescription z-f.jpg)"
# oczekiwane: skipped
# oczekiwane: bez -f: Jan Kowalski
# oczekiwane: z -f: [] profil: sRGB
```

### 3. Twardy limit rozmiaru

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
mkdir -p cms
jpegoptim -q -S28 -d cms zdjecie.jpg
r=$(stat -c%s cms/zdjecie.jpg); echo "rozmiar=$r"
test "$r" -lt 31000 && echo "w-granicach-limitu"
# oczekiwane: w-granicach-limitu
```

`-S` dobiera jakość skokowo, więc wynik bywa do kilku procent powyżej celu (`-S30` dał 30,8 KB).
Przy twardym limicie podaj cel z zapasem.

### 4. Najniższe `-m` spełniające próg ssimulacra2

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
"$SKILL_DIR/scripts/dobierz-max.sh" zdjecie.jpg 80 dobrane
# oczekiwane: zdjecie.jpg: -m
```

Wynik próby: `-m75`, 53 309 B (−16%), ssimulacra2 81,2; czas 2 s.

### 5. Kontrola uszkodzonej paczki przed publikacją

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg dobry.jpg
head -c 30000 dobry.jpg > uciety.jpg
jpegoptim -n --nofix -b dobry.jpg uciety.jpg > kontrola.csv 2>/dev/null || echo "kod=$?"
grep -c ',error$' kontrola.csv
# oczekiwane: kod=1
# oczekiwane: 1
```

Bez `--nofix` jpegoptim „naprawia” ucięty plik, dopełniając dane szarością, i kończy się kodem 0.
`-n` gwarantuje, że żaden plik nie zostanie zmieniony.

### 6. Potok stdin → stdout

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg zdjecie.jpg
jpegoptim --stdin --stdout -m75 - < zdjecie.jpg > mniejsze.jpg
magick identify -format '%m %wx%h\n' mniejsze.jpg
# oczekiwane: JPEG 640x480
```

Bez zaślepki `-` wersja 1.4.7 kończy się `file argument(s) missing` (kod 1). Wiersz raportu idzie
na stderr, obraz na stdout.

## Wyniki prób i wydajność (2026-10-10, danaco-nexus)

| Próba | Wynik |
|---|---|
| 60 zdjęć `podglad` (4,46 MB), bezstratnie, `-t` | średnio 0,03% — eksporty Unsplash są już zoptymalizowane |
| te same, `-f -m80 --strip-all --keep-icc -d` | 3,96 MB (−11,2%) w 3,3 s (0,55 s CPU; reszta to obciążony dysk) |
| 7 zdjęć, `-f -m80 --strip-all` | −15,7%, ssimulacra2 średnio 84,6 (82,1–87,6) |
| 7 zdjęć, `-f --strip-all` bezstratnie | −4,6% (głównie metadane) |
| plik sekwencyjny z aparatu (1920×1280) | bezstratnie −9,6%, z `--all-progressive` −13,5% |

Progi ssimulacra2 do decyzji: ≥ 85 zdjęcia marki i produktowe, ≥ 80 zdjęcia w treści strony
(różnicy nie widać obok siebie w skali 1:1), ≥ 70 miniatury. Program jest jednowątkowy: przy
setkach plików uruchom kilka procesów (`find … -print0 | xargs -0 -P 8 -n 8 jpegoptim …`); 60 zdjęć
1920 px przez `-P 16` zajęło 0,59 s zamiast 5 s.

## Pliki paczki

- `scripts/dobierz-max.sh` — uruchom, gdy trzeba wybrać najniższe `-m` dla progu ssimulacra2
  (argumenty: zdjęcie, próg, katalog wyniku; kod 2, gdy progu nie da się osiągnąć).
- `references/kody-i-bledy.md` — czytaj przy pisaniu skryptów wsadowych (kody wyjścia), przy
  nietypowym objawie (tabela błędów) i przy plikach CMYK albo raporcie CSV dla klienta.

## Powiązane programy

`mozjpeg-jpegtran` (bezstratne obroty i kadry), `mozjpeg-cjpeg`, `cjpegli` (nowe kodowanie z pliku
bezstratnego), `caesiumclt` (wsady wielu formatów), `exiftool` (metadane), `ssimulacra2`,
`butteraugli` (pomiar jakości), `magick`, `vips` (skalowanie przed optymalizacją).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jpegoptim` · danaco-id-0973 · plik `SKILL.md`
