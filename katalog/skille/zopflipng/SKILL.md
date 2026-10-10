---
name: zopflipng
description: "zopflipng 1.0.3 dociska bezstratnie pliki PNG algorytmem Zopfli (opcje -m, --iterations, --filters, --lossy_transparent, --keepchunks), a zopfli tworzy najmniejsze pliki gzip i zlib do prekompresji CSS, JS, SVG i JSON. Używaj, gdy trzeba wycisnąć ostatnie procenty z kilku kluczowych plików PNG (favicon, logo w nagłówku) albo przygotować statyczne zasoby jako .gz dla serwera. W pomiarze oxipng -o max -z daje wynik równy zopflipng -m albo lepszy i jest szybszy dzięki wielu wątkom, więc oxipng ma pierwszeństwo, a stratną paletę robi pngquant."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0998
  program: zopflipng
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "1.0.3"
---

# zopflipng

zopflipng przepakowuje strumień PNG algorytmem Zopfli, który szuka najlepszego układu bitów DEFLATE. Wynik jest
bezstratny, a koszt to czas: sekundy do kilkudziesięciu sekund na plik. Pomiar na tym serwerze pokazał jednak, że
`oxipng -o max -z` (też Zopfli, ale wielowątkowy i z lepszym doborem filtrów) daje wynik taki sam albo lepszy.
Dlatego ten plik uczy, kiedy zopflipng ma sens, a kiedy wystarczy oxipng, i jak sprawdzić to jednym poleceniem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `zopflipng` i `zopfli` (gzip, zlib, deflate), pakiet systemowy, wersja 1.0.3 |
| bez `-y` | pyta o nadpisanie istniejącego pliku wyjściowego i w skrypcie się zawiesza |
| istniejący plik wyjściowy | bez `-y` pyta (w skrypcie nie zapisuje); z `-y` nadpisuje nawet wtedy, gdy nowy wynik jest większy |
| `zopfli` | zapisuje `plik.gz` obok oryginału, oryginał zostaje; `-c` na stdout; `--i#` liczba iteracji |
| metadane | domyślnie usuwane poza IHDR, PLTE, tRNS, IDAT, IEND; `--keepchunks=iCCP` zachowuje profil |
| wielowątkowość | brak (jeden wątek), dlatego `oxipng -z` jest wielokrotnie szybszy na dużych plikach |

## Wynik pomiaru (rozmiar w bajtach, czas)

| Obraz | oryginał | `oxipng -o max -s` | `oxipng -o max -z -s` | `zopflipng -m` |
|---|---|---|---|---|
| ikona płaska 512 px (353 kolory) | 21 554 | 13 602 (0,26 s) | **12 883** (7,5 s) | 13 127 (9,4 s) |
| logo z gradientem 800 × 600 | 31 180 | 19 666 (0,29 s) | **19 225** (12,6 s) | 22 713 (15,6 s) |
| zrzut interfejsu z tekstem | 28 572 | 14 056 | **13 129** | **13 129** (4,4 s) |
| obraz 16 kolorów (paleta) | 13 683 | 7 510 | **7 112** | **7 112** (4,7 s) |
| zdjęcie 500 px zapisane jako PNG | 314 276 | 279 149 | 277 231 | **277 138** (12,3 s) |
| szum (plazma 300 × 200) | 326 814 | 324 527 | — | 324 507 (0,4 s) |

Wnioski: `zopflipng -m` zrównuje się z `oxipng -z` na zrzutach i palecie, przegrywa na gradiencie (o 18%) i na płaskiej ikonie
(2%), a na zdjęciu zyskuje 0,03%. Standardowa kolejność: `oxipng -o max -z -s` pierwszy; zopflipng tylko wtedy, gdy
potrzebne są jego opcje (`--lossy_transparent`, `--lossy_8bit`, `--keepchunks`, tryb `--prefix`) albo gdy dwa
kompresory dają wyniki do porównania w `scripts/porownaj-png.sh`.

## Przepisy

### Wersja i pomoc

```bash przepis
zopflipng --help 2>&1 | head -1
zopfli -h 2>&1 | head -1
# oczekiwane: ZopfliPNG, a Portable Network Graphics (PNG) image optimizer.
# oczekiwane: Usage: zopfli
```

### Porównanie kompresorów PNG i wybór zwycięzcy

```bash przepis
# limit: 300
magick -size 512x512 xc:white -fill '#1a2b6d' -draw 'circle 256,256 256,60' -fill '#e0662a' -draw 'rectangle 60,400 452,450' ikona.png
bash "$SKILL_DIR/scripts/porownaj-png.sh" ikona.png ikona-min.png > raport.txt
grep -E 'oxipng|zopflipng|zwycięzca' raport.txt | cut -c1-60
test -s ikona-min.png && echo wynik-zapisany
# oczekiwane: oxipng -o max
# oczekiwane: zopflipng -m
# oczekiwane: zwycięzca
# oczekiwane: wynik-zapisany
```

### Bez -y program pyta o nadpisanie i nie zapisuje

```bash przepis
magick -size 200x200 xc:'#1a2b6d' -fill '#e0662a' -draw 'circle 100,100 100,30' znak.png
zopflipng -y znak.png wynik.png > /dev/null
rozmiar=$(stat -c %s wynik.png)
zopflipng znak.png wynik.png < /dev/null 2>&1 | grep -o 'overwrite? (y/N)'
test "$(stat -c %s wynik.png)" -eq "$rozmiar" && echo "plik bez zmian"
# oczekiwane: overwrite? (y/N)
# oczekiwane: plik bez zmian
```

Z `-y` program nadpisuje istniejący plik wyjściowy także wtedy, gdy nowy wynik jest większy (próba: 2996 B zastąpione przez 2997 B po `-m`),
więc nie używaj tej samej nazwy wyjściowej do porównywania ustawień.

### Próba bez zapisu

```bash przepis
magick -size 300x300 xc:white -fill black -draw 'rectangle 20,20 280,280' bryla.png
zopflipng -d bryla.png nic.png 2>&1 | grep -oE 'Input size|Result size'
test ! -e nic.png && echo "nic nie zapisano"
# oczekiwane: Input size
# oczekiwane: Result size
# oczekiwane: nic nie zapisano
```

### Prekompresja zasobów do gzip

```bash przepis
mkdir statyczne
for _ in $(seq 1 2000); do echo '{"klucz":"wartość","liczba":12345,"lista":[1,2,3,4,5]}'; done > statyczne/dane.json
bash "$SKILL_DIR/scripts/prekompresja-gz.sh" statyczne > raport.txt
cat raport.txt | grep -E 'dane.json|razem' | cut -c1-70
gzip -t statyczne/dane.json.gz && echo "gzip poprawny"
# oczekiwane: dane.json
# oczekiwane: razem
# oczekiwane: gzip poprawny
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zadanie wisi lub nic nie zapisuje | brak `-y`, plik wyjściowy istnieje | `-y` w skryptach, nowa nazwa wyniku przy każdej próbie |
| wynik większy niż `oxipng` | gradienty, wiele filtrów, jeden wątek | `scripts/porownaj-png.sh` i wybór zwycięzcy |
| ani bajta zysku | plik o wysokiej entropii (szum, zdjęcie) | `magick identify -format %k`; użyj formatu stratnego (WebP, AVIF, JPEG) |
| profil kolorów zniknął | domyślne usuwanie chunków | `--keepchunks=iCCP` |
| długi czas | `-m` i `--iterations=500` na pliku większym niż 1 MB | najpierw `-d`, a duże pliki zostaw `oxipng -z` |
| `--lossy_transparent` zepsuł plik źródłowy | usuwa kolor pod pikselami o alfa 0 | tylko na plikach publikacyjnych, nie na źródłach |
| `.gz` obok oryginału znika po kasowaniu | `zopfli` nie nadpisuje, ale nie usuwa też źródła | oba pliki trzymaj razem; serwer wybiera `.gz` |
| animacja APNG | zopflipng jej nie obsługuje | `oxipng` dla APNG |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-przeplyw.md` | opcje zopflipng i zopfli, łańcuch pngquant → oxipng → zopflipng, wybór formatu zamiast kompresji |
| `references/serwowanie-gz.md` | prekompresja zasobów statycznych, konfiguracja serwera, weryfikacja |
| `scripts/porownaj-png.sh` | uruchamia oxipng i zopflipng na kopiach pliku, drukuje tabelę i zapisuje najmniejszy wynik |
| `scripts/prekompresja-gz.sh` | tworzy pliki `.gz` zopfli dla zasobów statycznych katalogu z kontrolą poprawności |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zopflipng` · danaco-id-0998 · plik `SKILL.md`
