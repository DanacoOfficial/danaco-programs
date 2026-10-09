---
name: pdfimpose
description: "Impozycja PDF — przestawia strony istniejącego dokumentu na arkusze do druku i ręcznego złożenia w broszurę, książeczkę, zin czy stos wizytówek, w ośmiu gotowych schematach oprawy (zeszytowa/saddle, klejona/hardcover, drutowa/wire, wizytówki/cards i inne). Sięgaj po ten skill, gdy PDF już istnieje (eksport z Scribusa/WeasyPrint/LibreOffice) i trzeba go przygotować do druku domowego lub małonakładowego z ręcznym składaniem/cięciem — nie do składu treści od zera ani do przemysłowej impozycji drukarni offsetowej z pełną automatyką spadów."
---

# pdfimpose — impozycja: broszura, składki, wizytówki z gotowego PDF

`pdfimpose` 2.9.0 (`/danaco-nexus/danaco-programs/bin/pdfimpose`, GPL-3.0+) układa strony PDF na arkuszach tak,
żeby po druku dwustronnym, złożeniu i cięciu powstała publikacja w dobrej kolejności. Narzędzie
nie skaluje stron i nie dodaje spadów — wynik zależy od tego, czy dobrze przygotujesz źródło i
dobierzesz schemat. Sprawdzone 02.10.2026 na danaco-nexus na makietach z ponumerowanymi stronami
(`references/makieta.sh`). Każde wywołanie: < 0,1 s.

## 1. Pojęcia i decyzje przed impozycją

**Rodzaj oprawy → schemat:**

| Publikacja | Oprawa | Schemat | Liczba stron źródła |
|---|---|---|---|
| broszura, katalog, program imprezy do ok. 48–64 stron | zeszytowa (zszywki w grzbiecie) | `saddle` | wielokrotność 4 |
| książka, raport > 64 stron | klejona lub szyta ze składek | `hardcover` + `--group` | wielokrotność 4 × liczba kartek w składce |
| materiały szkoleniowe, notatniki | spirala/drut, kartki luzem | `wire` | dowolna (parzysta przy druku dwustronnym) |
| kilka egzemplarzy małej książeczki z jednego arkusza | cięcie + stos + złożenie | `cutstackfold` | wielokrotność 4 |
| to samo, każdy egzemplarz osobno | cięcie + złożenie każdego | `copycutfold` | jw. |
| wizytówki, fiszki (przód/tył) | cięcie | `cards` (`--back tył.pdf`) | dowolna |
| zin z jednej kartki | składanie + nacięcie | `onepagezine` | 8 |

`perfect` to stara nazwa `hardcover` (ostrzeżenie o wycofaniu).

**Liczba stron.** Zeszyt to złożone na pół arkusze włożone w siebie: każdy arkusz = 4 strony.
10 stron źródła daje 3 arkusze (12 stron) — pdfimpose **dopełnia pustymi stronami na końcu**, więc
tylna okładka (strona 10) trafia do środka. Sprawdzone: bez `--last` arkusz zewnętrzny ma po lewej
pustą stronę zamiast okładki. **`--last 1`** zatrzymuje ostatnią stronę na tylnej okładce
(arkusz 1 przód: `S10 S01`). Lepiej: zaprojektuj liczbę stron jako wielokrotność 4 i puste strony
wstaw świadomie (np. „Notatki” przed tylną okładką).

**Format arkusza.** Domowa drukarka: A4 → broszura A5 (2 strony obok siebie, `--signature 2x1`),
A6 → 4 strony na stronie arkusza. Drukarka nie drukuje do krawędzi (zwykle 3–5 mm martwego pola) —
treść na stronie źródłowej trzymaj ≥ 8 mm od krawędzi; tło do krawędzi (spad) w druku domowym jest
niemożliwe bez większego papieru i docięcia.

**Spady i marginesy.** pdfimpose ma tylko `--imargin` (odstęp wokół każdej strony źródłowej — zapas
na niedokładne cięcie) i `--omargin` (margines arkusza — na martwe pole drukarki). Spad drukarski
(3 mm tła poza formatem netto) musi być już w źródle (strona większa o 2 × 3 mm), a linie cięcia
nanosi `--mark crop`. Zalecenie programu: `omargin` = połowa `imargin`.

**Narastanie (creep).** W grubym zeszycie środkowe kartki wystają po złożeniu; po przycięciu
strony środkowe są węższe. Opcja `--creep` jest według autora **zepsuta** (`--help`: „This option is
broken… computed space might be wrong”) — nie używaj jej. Zamiast tego: wewnętrzny margines przy
grzbiecie ≥ 12 mm i zewnętrzny ≥ 10 mm, a przy > 40 stronach zeszytu — oprawa ze składek.

## 2. Wielkość arkusza: `--signature` zamiast `--format`

`--format A4` „mieści tyle stron, ile się da”, ale wynik bywa **większy niż A4** — sprawdzone:

| Źródło | Opcja | Wynik (pt) | A4 = 841,9 × 595,3 / 595,3 × 841,9 |
|---|---|---|---|
| 10 × A5 `saddle` | `--format A4` | 851,0 × 599,7 | za duży o 3,4 × 1,6 mm — drukarka przeskaluje lub obetnie |
| 10 × A5 `saddle` | `--signature 2x1` | 839,1 × 595,3 | dokładnie 2 × A5 |
| 8 × A6 `cutstackfold` | `--format A4` | 597,5 × 845,0 | za duży |
| 8 × A6 `cutstackfold` | `--signature 1x2` | 595,3 × 839,1 | dokładnie A4 |
| 10 × A5 `saddle` | `--signature 2x1 --imargin 20 --omargin 10` | 859,1 × 615,3 | marginesy **powiększają** arkusz — nie mieści się na A4 |

Zasady:
- Podawaj `--signature KOLxWIER` i sprawdź `pdfinfo wynik.pdf | grep 'Page size'`.
- W schematach ze składaniem (`saddle`, `hardcover`, `cutstackfold`, `copycutfold`) jedna komórka
  sygnatury to **złożona kartka z dwiema stronami** — dlatego A6 na A4 to `1x2`, nie `2x2` (`2x2`
  dało arkusz 1190,6 × 839,1 pt, czyli A3).
- Marginesy dodają się do arkusza. Żeby zmieścić A5 z marginesami na A4, zmniejsz źródło (eksport
  w mniejszym formacie albo skalowanie przed impozycją) albo drukuj z „dopasuj do strony” i zmierz
  wydruk — skala zmienia wymiar netto.
- Druk dwustronny: dla arkuszy poziomych (A4 z dwiema stronami A5) w sterowniku wybierz
  „odwracanie wzdłuż krótszej krawędzi”; błędna krawędź daje odwrócone do góry nogami strony
  parzyste — pierwszy arkusz zawsze na próbę.

## 3. Przepisy

### Przepis 1 — broszura A5 na A4, zeszyt

```bash
pdfinfo broszura-a5.pdf | grep -E 'Pages|Page size'      # 419,5 × 595,3 pt = A5; liczba stron
pdfimpose saddle --signature 2x1 --last 1 --mark crop -o broszura-druk.pdf broszura-a5.pdf
pdfinfo broszura-druk.pdf | grep -E 'Pages|Page size'    # 839,1 × 595,3 pt
```
Druk: dwustronnie, krótsza krawędź, 100% (bez dopasowania). Złóż wszystkie arkusze razem, zszyj
w grzbiecie (2 zszywki ok. 1/4 wysokości od krawędzi).
`--mark crop` bez marginesów nie ma gdzie narysować znaczników (sprawdzone na podglądzie: niewidoczne);
przy cięciu po złożeniu dodaj `--imargin 10 --omargin 5` i zmniejsz źródło.

### Przepis 2 — makieta: sprawdź kolejność przed drukiem

```bash
/danaco-nexus/danaco-programs/katalog/skille/pdfimpose/references/makieta.sh 10 A5 saddle --signature 2x1 --last 1
```
Wynik (sprawdzony):
```
zrodlo: 10 stron A5; wynik: 6 stron, 839.055 x 595.276 pts
arkusz 1 przod: S10 S01
arkusz 1 tyl  : S02            ← pusta strona obok S02 (dopełnienie)
arkusz 2 przod: S03
arkusz 2 tyl  : S04 S09
arkusz 3 przod: S08 S05
arkusz 3 tyl  : S06 S07
```
Zasada kontroli zeszytu: na każdej stronie arkusza numery sumują się do (liczba stron po dopełnieniu
+ 1) — tu 13 (10+3 i 4+9 itd.); środek zeszytu to dwie kolejne strony (S06 S07). Makieta tworzy też
`makieta-impose.pdf` — wydrukuj ją na zwykłym papierze, złóż i porównaj, zanim zużyjesz docelowy papier.

### Przepis 3 — książka ze składek (oprawa klejona/szyta)

```bash
pdfimpose hardcover --signature 2x1 --group 4 -o ksiazka-druk.pdf ksiazka-a5.pdf
```
`--group N` = N kartek w jednej składce (4 kartki = 16 stron). Sprawdzone na 16 stronach:
`--group 1` → każda kartka osobno (S04 S01 | S02 S03 | S08 S05 …), `--group 2` → dwie składki po
8 stron (S08 S01 | S02 S07 | … | S16 S09 …). Typowa składka: 4 kartki papieru 80–100 g. Składki
złóż osobno, ułóż w kolejności, zszyj nićmi lub sklej grzbiet. W `saddle` `--group` nie zmienia
układu (zawsze jeden zeszyt).

### Przepis 4 — ulotki/książeczki A6 z A4

```bash
pdfimpose cutstackfold --signature 1x2 -o a6-druk.pdf ulotka-a6.pdf     # 8 stron A6 → 2 strony A4
```
Druk dwustronnie, przetnij arkusz na pół (poziomo), połóż kawałki w stos, złóż razem → książeczka A6.
`copycutfold` — każdy kawałek to osobny egzemplarz (kilka kopii tej samej książeczki z jednego arkusza).

### Przepis 5 — wizytówki

```bash
pdfimpose cards --back tyl.pdf --format A4 -o wizytowki-druk.pdf przod.pdf
```
Wizytówka 85 × 55 mm z 2 mm spadu na stronę → źródło 89 × 59 mm; `--mark crop` + gilotyna.
Przy druku w drukarni cyfrowej wyślij zwykle **nieimponowany** PDF ze spadem — drukarnia imponuje
sama na swój arkusz (SRA3) — pdfimpose służy do druku własnego.

### Przepis 6 — powtarzalne zlecenie z pliku konfiguracji

```ini
# broszura.cfg
[general]
schema = saddle
output = broszura-druk.pdf
[saddle]
signature = 2x1
last = 1
mark = crop
```
`pdfimpose apply broszura.cfg nowy-numer.pdf` — plik z wiersza poleceń zastępuje ten z konfiguracji.

## 4. Kontrola jakości przed wysłaniem do druku

| Kontrola | Polecenie | Próg |
|---|---|---|
| format źródła jednolity | `pdfinfo -f 1 -l 999 zrodlo.pdf \| grep 'Page.*size' \| sed 's/Page *[0-9]* //' \| sort -u` | jeden rozmiar (mieszane rozmiary psują układ) |
| liczba stron | `pdfinfo` | wielokrotność 4 (zeszyt) albo świadome dopełnienie + `--last` |
| wymiar arkusza | `pdfinfo wynik.pdf \| grep 'Page size'` | ≤ papier (A4: 595,3 × 841,9 pt) |
| kolejność | `makieta.sh` z tymi samymi opcjami | sumy numerów stałe, środek = dwie kolejne strony |
| podgląd | `pdftoppm -r 40 -png wynik.pdf podglad` i obejrzenie | orientacja, znaczniki cięcia widoczne |
| wydruk próbny | jeden komplet na zwykłym papierze | strony parzyste nieodwrócone, marginesy przy grzbiecie |

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tylna okładka w środku broszury | dopełnienie pustymi stronami na końcu | `--last 1` albo liczba stron = wielokrotność 4 |
| wydruk pomniejszony / obcięty | arkusz większy niż papier (`--format`, marginesy) | `--signature`, sprawdź `pdfinfo` |
| co druga strona do góry nogami | odwracanie wzdłuż złej krawędzi | krótsza krawędź dla arkuszy poziomych |
| brak znaczników cięcia | `--mark crop` bez `--imargin/--omargin` | dodaj marginesy |
| środkowe strony za wąskie po przycięciu | narastanie grubego zeszytu (`--creep` zepsuty) | większy margines wewnętrzny; składki zamiast zeszytu |
| A6 wyszło na A3 | `--signature 2x2` w schemacie ze składaniem | `1x2` (komórka = złożona kartka) |
| dziwny układ przy różnych rozmiarach stron | źródło z mieszanymi formatami | ujednolić eksport przed impozycją |

## 6. Łączenie z innymi programami

- Skład źródła: `typst`, `weasyprint` (`@page{size:A5}`), `scribus`, `pagedjs-cli`, LibreOffice.
- `pdfinfo`, `pdftotext` (Poppler) — kontrola wymiarów i kolejności; `pdftoppm` — podgląd.
- `qpdf --pages` — dołożenie pustych stron lub okładki przed impozycją; `pdfcpu` — znaki wodne, boxy.
- `gs` — konwersja do PDF/X lub CMYK, gdy plik idzie do drukarni (po skladzie, przed impozycją).

Licencja: pdfimpose — GPL-3.0-or-later; wynikowe pliki nie podlegają licencji narzędzia.
