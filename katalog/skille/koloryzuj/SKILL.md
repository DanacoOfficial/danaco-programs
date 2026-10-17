---
name: koloryzuj
description: "Koloryzuje czarno-białe zdjęcia archiwalne modelem DDColor na CPU, plik albo cały katalog naraz, w kilka do kilkunastu sekund, zachowując jasność i wymiary oryginału. Używaj zawsze, gdy pada „pokoloruj stare zdjęcie”, „ożyw kolorami archiwalne zdjęcie do historii firmy, kroniki albo strony o nas”, „koloryzacja skanów czarno-białych”, także gdy użytkownik nie wymienia DDColor. Kolory są zgadywane przez model — wiarygodne dla skóry, nieba i roślinności, często błędne dla neonów, ubrań i przedmiotów, dlatego wynik opisuj jako koloryzację cyfrową. Model przemalowuje także zdjęcia już kolorowe, więc katalog mieszany najpierw filtruj nasyceniem. Twarze na starych zdjęciach naprawia python-twarze, powiększenie realesrgan, rysy i zabrudzenia iopaint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0975
  program: koloryzuj
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "DDColor 2adb63f"
---

# koloryzuj — koloryzacja zdjęć czarno-białych

Model nakłada wyuczone barwy na kanał jasności: jasność i wymiary zostają, barwa jest
prawdopodobna, ale nie odtworzona. Koloryzacja to punkt wyjścia do przeglądu przez człowieka, nie
rekonstrukcja historyczna.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `koloryzuj` (DDColor, wersja 2adb63f, wagi lokalne — bez sieci) |
| wywołanie | `koloryzuj WEJŚCIE [-o WYJŚCIE] [--rozmiar N] [--watki N] [--model ŚCIEŻKA]` |
| wejście | plik albo katalog (model ładuje się raz dla całego katalogu) |
| czas | obraz 400 px przy obciążonym serwerze ok. 12 s z ładowaniem; samo przetwarzanie 2–3 s na zdjęcie |
| pamięć | 2,2 GB (`--rozmiar 256`), 2,4 GB (512, domyślnie), 5 GB (1024) |

| Zadanie | Program |
|---|---|
| koloryzacja zdjęć czarno-białych | `koloryzuj` |
| twarze na starych, rozmytych zdjęciach | `python-twarze` |
| powiększenie małego skanu | `realesrgan` (po koloryzacji) |
| rysy, plamy, zagięcia skanu | `iopaint` |
| koloryzacja według źródeł, kolor jako informacja | `gimp`, `krita` (ręcznie) |

## Przepisy

### Przepis 1. Koloryzacja pliku i kontrola nasycenia

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 400x -colorspace gray szary.png
nice -n 10 koloryzuj szary.png -o kolor.png --rozmiar 256 --watki 4 > log.txt 2>&1
vipsheader kolor.png
magick kolor.png -colorspace HSB -channel G -separate -format "%[fx:mean*255 > 30 ? 1 : 0]\n" info: | sed 's/1/pokolorowano/'
# oczekiwane: kolor.png: 400x267 uchar, 3 bands, srgb
# oczekiwane: pokolorowano
```

Średnie nasycenie (kanał S w HSB) bliskie zeru oznacza, że koloryzacja się nie udała — dobra kontrola
w skrypcie; nie mówi jednak, czy kolor jest poprawny.

### Przepis 2. Cały katalog jednym wywołaniem

```bash przepis
# limit: 300
mkdir skany
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 300x -colorspace gray skany/a.png
cp skany/a.png skany/b.png
nice -n 10 koloryzuj skany/ -o kolor/ --rozmiar 256 --watki 4 > log.txt 2>&1
ls kolor
# oczekiwane: a.png
# oczekiwane: b.png
```

Wagi ładują się raz dla katalogu — przy kronice z kilkudziesięciu zdjęć zawsze podawaj katalog, nie
pętlę wywołań.

### Przepis 3. Zdjęcie już kolorowe zostaje przemalowane

```bash przepis
# limit: 300
magick -size 400x300 gradient:"#e0662a"-"#1a2b6d" kolorowe.png
nice -n 10 koloryzuj kolorowe.png -o wynik.png --rozmiar 256 --watki 4 > log.txt 2>&1
magick compare -metric AE kolorowe.png wynik.png null: > ae.txt 2>&1 || true; cat ae.txt; echo
# oczekiwane: 120000 (1)
```

Wszystkie 120 000 pikseli gradientu w barwach marki zmieniły kolor. Katalog mieszany filtruj przed
koloryzacją: do `koloryzuj` tylko pliki ze średnim nasyceniem bliskim zeru
(`magick plik -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:`).

### Przepis 4. Jasność zachowana, barwa zgadywana

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 400x wzorzec.png
magick wzorzec.png -colorspace gray szary.png
nice -n 10 koloryzuj szary.png -o kolor.png --rozmiar 256 --watki 4 > log.txt 2>&1
python-ocena "$SKILL_DIR/scripts/ocena-koloryzacji.py" szary.png kolor.png | grep -o 'L_roznica=0'
python-ocena "$SKILL_DIR/scripts/ocena-koloryzacji.py" wzorzec.png kolor.png | grep -o 'barwnosc wzorzec=[0-9.]*'
# oczekiwane: L_roznica=0
# oczekiwane: barwnosc wzorzec=85.6
```

Różnica jasności względem szarego wejścia to ok. 0,1 — model zmienia tylko barwę. Skrypt porównuje
też barwność i ΔE2000 z kolorowym wzorcem; pomiary i wnioski o wierności w `references/wiernosc-barw.md`.

## Przygotowanie skanu

Ramka, passe-partout i podpisy skanu zaburzają barwy — najpierw wykadruj samo zdjęcie (`magick
-crop`, `vips crop`). Duże skany zmniejsz do ok. 1500 px na podgląd; `--rozmiar` steruje rozdzielczością
wewnętrzną modelu, wynik ma zawsze wymiary wejścia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zdjęcie kolorowe przemalowane | model nie wykrywa koloru | filtr nasycenia przed wsadem |
| niebieskie neony wyszły pomarańczowe | barwa zgadywana | opis „koloryzacja cyfrowa”, ręczna korekta |
| przesycone barwy | typowe dla DDColor (do 2,5×) | `--rozmiar 256–512`, korekta nasycenia `magick -modulate` |
| dziwne kolory przy krawędziach | ramka lub podpis skanu | kadrowanie przed koloryzacją |
| długi czas na dużym skanie | `--rozmiar 1024`, duży obraz | `--rozmiar 256–512` |
| rysy zostały | `koloryzuj` tylko koloruje | `iopaint` przed koloryzacją |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/ocena-koloryzacji.py` | porównanie wyniku z kolorowym wzorcem albo szarym wejściem: barwność, ΔE2000, jasność (uruchamiaj `python-ocena`) |
| `references/wiernosc-barw.md` | decyzja, czy koloryzacja nadaje się do materiału, dobór `--rozmiar`, typowe pomyłki barw |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `koloryzuj` · danaco-id-0975 · plik `SKILL.md`
