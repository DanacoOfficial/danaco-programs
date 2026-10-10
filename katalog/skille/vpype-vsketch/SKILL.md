---
name: vpype-vsketch
description: "vpype (nakładka vpype-vsketch, vpype 1.15.0) to potok narzędzi do obróbki rysunków liniowych SVG pod ploter pisakowy, laser i ploter tnący: scalanie końców linii, upraszczanie, sortowanie trasy pisaka z 2-opt (przejazdy pen-up mniejsze o ponad 95%), kadrowanie do formatu z marginesem, skład wielu kopii na arkuszu blokiem grid, warstwy pisaków, statystyki długości i granic oraz zapis HPGL dla starszych ploterów. Paczka daje skrypty przygotuj-do-plotera.sh i arkusz-siatka.sh. Używaj, gdy SVG ma trafić na ploter lub laser, trzeba oszacować czas plotowania albo ułożyć wzór na arkuszu. Generowanie wzorów z kodu to vsk, obróbkę SVG na stronę svgo, rastry magick."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0623
  program: vpype-vsketch
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "vpype 1.15.0"
---

# vpype-vsketch

`vpype` łączy podpolecenia w jeden potok jak `ffmpeg`, tylko dla geometrii linii. Rozumie linie, nie tylko rysunek SVG, więc realnie optymalizuje drogę pisaka (mniej podniesień, krótsza trasa).
Na serwerze działa jako nakładka `vpype-vsketch` w tym samym środowisku Pythona co `vsk` (gołego `vpype` nie ma w PATH).

## Kiedy vpype-vsketch, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| optymalizacja trasy pisaka, kadr na format, skład na arkusz, HPGL | `vpype-vsketch` |
| generowanie wzoru z kodu, serie wariantów | `vsk` |
| zwykła optymalizacja SVG na stronę WWW | `svgo` |
| wypełnienia, gradienty, tekst do wektoryzacji | `potrace`, `inkscape` (vpype czyta wyłącznie linie) |
| podgląd rastrowy | `magick`, `resvg` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `vpype-vsketch` → `…/grafika/vsketch/srodowisko/bin/vpype`, `vpype-vsketch --version` → `vpype 1.15.0` |
| praca | tylko CPU, ułamki sekundy na plik, brak modeli |
| ograniczenie | czyta tylko linie; wypełnienia, gradienty i tekst pomija |
| sprawdzenie przed ploterem | `vpype-vsketch read plik.svg stat` (długość linii, pen-up, liczba ścieżek, granice) |

## Przepisy

### Przygotowanie pliku do plotera: czyszczenie, sortowanie trasy, kadr

```bash przepis
vpype-vsketch -s 0 random -n 600 -a 18cm 26cm layout a4 write kreski.svg > /dev/null 2>&1
$SKILL_DIR/scripts/przygotuj-do-plotera.sh kreski.svg gotowy.svg a4 10mm
# oczekiwane: skrócenie przejazdów: 9
# oczekiwane: ścieżek: 600
# oczekiwane: OK gotowy.svg
```

Test: 600 losowych kresek, przejazdy pen-up spadają z około 263 tys. do około 10 tys. px (minus 96%). `linesort` jest obowiązkowy przed każdym plotowaniem, a `--two-opt` kosztuje ułamek sekundy.
Szczegóły pomiaru: `references/optymalizacja-trasy.md`.

### Statystyki rysunku

```bash przepis
vpype-vsketch -s 0 random -n 600 -a 18cm 26cm layout a4 write kreski.svg > /dev/null 2>&1
vpype-vsketch read kreski.svg stat 2>&1 | grep -E "Path count|Segment count|Pen-up length" | sort -u
vpype-vsketch read kreski.svg linesort --two-opt stat 2>&1 | grep -c "Path count: 600"
# oczekiwane: Path count: 600
# oczekiwane: Pen-up length: 26
# oczekiwane: 2
```

Stosunek pen-up do długości linii przelicza się wprost na czas plotowania; brak fizycznego plotera na serwerze sprawia, że to jedyna weryfikacja zdalna.

### Skład kopii wzoru na arkuszu

```bash przepis
vpype-vsketch -s 0 random -n 40 -a 10cm 10cm write wzor.svg > /dev/null 2>&1
$SKILL_DIR/scripts/arkusz-siatka.sh wzor.svg arkusz.svg 2 2 6cm a5
# oczekiwane: OK arkusz.svg (160 ścieżek)
```

Blok `grid -o 7cm 7cm 2 2 … end` powtarza komendy dla każdej komórki, a `layout a5` wyśrodkowuje całość na stronie.

### Zapis HPGL dla plotera pisakowego

```bash przepis
vpype-vsketch -s 0 random -n 100 -a 18cm 26cm layout a4 write plik.svg > /dev/null 2>&1
vpype-vsketch read plik.svg pagesize a4 write -d hp7475a plik.hpgl 2>&1 | grep -c "Metric mode"
head -c 13 plik.hpgl
echo
vpype-vsketch random -n 5 write -d hp7475a bez.hpgl 2>&1 | grep -o 'page size could not be inferred'
# oczekiwane: 1
# oczekiwane: IN;DF;PS4;SP1
# oczekiwane: page size could not be inferred
```

`write -d MODEL` wymaga znanego rozmiaru strony: `pagesize` w potoku albo `-p FORMAT`. Komunikat „The plotter must be configured in Metric mode” to uwaga dla operatora plotera, nie błąd.

### Warstwy pisaków osobno

```bash przepis
vpype-vsketch -s 0 random -l 1 -n 30 random -l 2 -n 30 forlayer linesort --two-opt end stat 2>&1 | grep -m1 "Layer count"
# oczekiwane: Layer count: 2
```

`forlayer … end` stosuje komendy do każdej warstwy z osobna (inna operacja dla każdego pisaka); `layer --list` nie istnieje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `the plotter page size could not be inferred` | `write -d` bez znanego rozmiaru strony | `pagesize FORMAT` w potoku albo `-p FORMAT` |
| fragmenty rysunku znikają | wypełnienia, gradienty i tekst są pomijane | obrysy: `potrace`, kreskowanie, tekst na krzywe w `inkscape` |
| rysunek ma złe wymiary | brak `layout` | `layout --fit-to-margins 5mm a4` |
| plik niepoprawny po zapisie | `write` nie jest ostatnie w potoku | `write` zawsze na końcu |
| laser tnie dwa razy w tym samym miejscu | nakładające się odcinki | `linemerge -t`, `filter` |
| czas plotowania dłuższy od oczekiwanego | brak `linesort` | `linesort --two-opt` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przygotuj-do-plotera.sh` | gotowy łańcuch porządkujący z pomiarem pen-up przed i po oraz kadrem na format |
| `scripts/arkusz-siatka.sh` | kilka kopii wzoru na jednym arkuszu |
| `references/komendy-vpype.md` | komendy potoku, warstwy, bloki `forlayer` i `grid`, generatory, zapis HPGL |
| `references/optymalizacja-trasy.md` | pomiary `linesort`, szacowanie czasu, kontrola granic strony, tolerancje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vpype-vsketch` · danaco-id-0623 · plik `SKILL.md`
