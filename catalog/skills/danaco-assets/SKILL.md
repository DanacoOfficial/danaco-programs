---
name: danaco-assets
description: "danaco-assets: jedno wyszukiwanie po gotowych zasobach serwera (biblioteki npm, szablony stron, bloki, zestawy ikon, kroje spoza Google Fonts, ilustracje, tekstury, modele 3D, animacje Lottie, dźwięki) oraz metoda doboru zasobów do projektu: najpierw koncepcja i karta zestawu, potem wąskie wyszukiwanie, arkusz porównawczy obejrzany wzrokiem, spójny zestaw (jeden styl ikon, para krojów z kompletem ą ę ł ś ż ź ć ń ó, zdjęcia w rozmiarach) i kontrola przed oddaniem. OBOWIĄZKOWO użyj przy każdej stronie, aplikacji, identyfikacji lub prezentacji, która potrzebuje ikon, kroju, zdjęć, ilustracji, tekstur albo gotowca, zamiast brać pierwsze trafienie, krój z pamięci albo pobierać z internetu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0100
  program: danaco-assets
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "narzędzie wewnętrzne"
---

# danaco-assets: dobór zasobów do projektu

Program `danaco-assets` odpowiada na pytanie „co już mamy na serwerze”. Ta paczka uczy drugiej połowy
pracy, w której agenci zwykle zawodzą: **co z tego wybrać i jak zbudować zestaw, który ma jeden głos**.
Zasoby pasujące osobno, ale dobrane bez koncepcji, dają wynik poprawny i płaski: ikony z trzech zestawów,
krój „bo popularny”, zdjęcie o przypadkowym nastroju.

## Jak myśleć o zadaniu

1. **Koncepcja przed wyszukiwaniem.** Z idei projektu (skill `myslenie-koncepcyjne`) wyprowadź kartę
   zestawu: pismo, ikony, zdjęcia, kolor, faktura. Wyszukiwanie wyraża te decyzje filtrami.
2. **Wąsko, nie szeroko.** Trzech do czterech kandydatów na potrzebę, z filtrami z karty. Nie dwadzieścia.
3. **Oczy, nie opisy.** Wybór rozstrzyga arkusz PNG obejrzany narzędziem Read. Opis w katalogu mówi, czym
   zasób jest, nie jak wygląda: `pottery` w indeksie zdjęć daje sukulenta i miskę z kokosem.
4. **Zestaw, nie zbiór.** Jeden zestaw ikon, jedna para krojów, zdjęcia z jednego światła. Test: zamiana
   nazwy marki, zdanie idei, jeden głos (`references/selection-for-concept.md`).
5. **Zapis decyzji** w projekcie: potrzeba, wybór, powód, polecenie.

## Przepływ w skrócie

| Krok | Działanie | Plik |
|---|---|---|
| 1 | przegląd wzorców (`wzorce-przegladaj`, hook wymaga 3 arkuszy) | skill `wzorce-przegladaj` |
| 2 | koncepcja i karta zestawu | `references/selection-for-concept.md` |
| 3 | `danaco-assets statystyki`, po jednym wyszukiwaniu na potrzebę | ten plik, niżej |
| 4 | krój: `kroje-szukaj`, pokrycie glifów, arkusz pary | `references/typefaces-pairs-and-glyphs.md` |
| 5 | ikony: `danaco-icon`, arkusz w 16/24/48 px | `references/icons-single-style.md` |
| 6 | zdjęcia, ilustracje, tekstury, 3D, ruch | `references/photos-illustrations-textures.md` |
| 7 | ocena arkuszy wzrokiem | `references/contact-sheet-evaluation.md` |
| 8 | kontrola zestawu przed oddaniem | `scripts/sprawdz-zestaw.py` |

Przed wyszukiwaniem obejrzyj drzewo kategorii (`danaco-assets kategorie [rodzaj] [kategoria]`), potem wybierz kategorię i podkategorię i dopiero wtedy szukaj z `--kategoria` i `--podkategoria`: wynik zawężony do tematu jest trafniejszy niż szeroka fraza.

**Najpierw arkusz, potem kod.** Gotowiec, którego wygląd decyduje o wyborze (ikony, emoji 3D, kroje, ilustracje, tła, wzory, tekstury, szablony e-maili), wybierasz z arkusza z numerami: `danaco-assets arkusz <rodzaj> <kategoria> [podkategoria]`, obejrzanego narzędziem Read. Dopiero numer z arkusza zamieniasz na identyfikator i ścieżkę z pliku `.json` obok i dopiero wtedy bierzesz kod albo plik (`references/numbered-contact-sheet.md`).

Całość krok po kroku z decyzjami na krawędziach: `references/workflow.md`; rozpracowany przykład:
`references/example-ceramics-studio.md`; lista błędów: `references/common-agent-mistakes.md`.

## Kiedy ten program, a kiedy sąsiad

`danaco-assets` nie dubluje wyspecjalizowanych programów, tylko wskazuje zasób i odsyła.

| Potrzeba | Narzędzie |
|---|---|
| czy mamy bibliotekę npm, szablon, ilustrację, model 3D, Lottie, dźwięk | **`danaco-assets`** |
| konkretna ikona jako SVG, arkusz ikon | `danaco-icon` |
| krój z polskimi znakami, osie, ścieżki plików | `kroje-szukaj` (Google Fonts przez `danaco-kroj`) |
| plansza porównania krojów, napis logo w krzywych, podzbiór WOFF2 | `hb-view`, `fonttools`, `glyphhanger` |
| zdjęcie na stronę (plik opisu w zestawie) | `zdjecia-szukaj` (ludzie i biznes `pixabay`, dzieła dawne `muzea-cc0`) |
| bloki i sekcje stron do skopiowania | `bloki-ui`, `danaco-web-catalog` |
| logotypy marek | `logo-marki` |
| SVG: czyszczenie, składanie logo | `svgo`, skill `inkscape` |
| klasy i tokeny stylów | skill `tailwindcss` |
| ocena i metryki wyniku w Pythonie | skill `python-ocena`; ocena estetyki `ocena-estetyki` |

## Polecenie i opcje

```
danaco-assets szukaj [FRAZA...] [--rodzaj R] [--kategoria K] [--podkategoria P] [--limit N] [--wszystkie] [--json]
danaco-assets kategorie [rodzaj] [kategoria] [--json]
danaco-assets arkusz RODZAJ KATEGORIA [PODKATEGORIA] [--strona N] [--na-strone N] [--przebuduj]
danaco-assets statystyki [--json]
```

| Opcja | Znaczenie |
|---|---|
| `--rodzaj R` | `biblioteka`, `szablon`, `bloki`, `ikony`, `kroj`, `grafika`, `3d`, `animacja`, `ruch`, `dzwiek` |
| `--limit N` | liczba wyników; `0` oznacza wszystko (zapisuj do pliku) |
| `--kategoria K`, `--podkategoria P` | zawężają szukanie do pojedynczych zasobów z `zasoby/kategorie/*.json` (fraza opcjonalna); drzewo: `kategorie` |
| `arkusz`: `--strona N`, `--na-strone N` | numer planszy (bez niego wszystkie) i liczba pozycji na planszy (domyślnie 100; kroje i szablony e-mail 24) |
| `arkusz`: `--przebuduj` | pomija zapamiętany arkusz; domyślnie odbudowa następuje tylko po zmianie listy albo podglądów. Budowa wszystkich stron kategorii (bez `--strona`) przenosi do kosza strony o numerach większych niż nowa liczba plansz |
| `--wszystkie` | dołącza szablony archiwalne |
| `--json` | `{"liczba": N, "wyniki": [{rodzaj, id, nazwa, kategoria, opis, sciezka, zrodlo, ...}]}` |

Zasoby leżą w `/danaco-nexus/danaco-programs/assets` (tylko do odczytu; pliki biblioteczne to twarde dowiązania
do magazynu pnpm, więc zmiana trafiłaby do każdego projektu). Zawsze kopiuj do katalogu projektu.

### Jak działa wyszukiwanie

- Słowa frazy łączy AND; trafienie w nazwę waży 3, w id lub kategorię 2, w opis 1.
- Opisy są w języku mieszanym: `postac --rodzaj 3d` daje 0, `character` modele Kenney; `klik --rodzaj dzwiek`
  daje 2, `click` 0. Przy zerze: drugi język, jedno słowo, poluzowanie rodzaju.
- Błędny `--rodzaj` i brak wyników dają ten sam komunikat „Brak wynikow.” z kodem 0.
- Zestawy ikon są tu opisane, ale nie rozbite na pojedyncze ikony: konkretną ikonę znajdzie `danaco-icon`.

## Wzory zapytań (obie postacie frazy)

| Potrzeba | Polska | Angielska | Rodzaj |
|---|---|---|---|
| wykresy | `wykres` | `chart` | `biblioteka` |
| tabele danych | `tabela` | `table` | `biblioteka` |
| strona portfolio | `portfolio` | `portfolio` | `szablon` |
| postać 3D | `postac` | `character` | `3d` |
| dźwięk kliknięcia | `klik` | `click` | `dzwiek` |
| animacja ładowania | `ladowanie` | `loading` | `animacja` |
| ilustracja | `ilustracja` | `illustration` | `grafika` |
| ikony animowane, 3D | `animowane` | `animated`, `3d` | `ikony` |

## Narzędzia paczki

| Skrypt | Co robi | Kiedy |
|---|---|---|
| `scripts/pokrycie-glifow.py` | 18 polskich liter, znaki typograficzne, osie i cechy OpenType; kod 1 przy braku | każdy krój przed wyborem |
| `scripts/arkusz-pary.sh` | arkusz pary krojów z ogonkami na tle i tuszu projektu; osie nagłówka | wybór pary |
| `scripts/arkusz-zdjec.sh` | arkusz miniatur kandydatów (ID z `zdjecia-szukaj`) | wybór zdjęć |
| `scripts/sprawdz-zestaw.py` | kroje 18/18, ikony jedna grubość i siatka, zdjęcia do 350 KB z plikiem opisu obok | przed oddaniem |
| `scripts/ocen-pakiet.sh` | karta biblioteki npm: wersja, ESM, peer, typy | wybór biblioteki |
| `scripts/zasoby-szukaj.sh` | obejście przez manifesty, gdy program nie działa | awaria |

## Przepisy

Przepisy nie zmieniają zasobów serwera; wyniki zależą od stabilnych pozycji i stałych komunikatów.

### Przepis 1: statystyki zasobów

```bash przepis
danaco-assets statystyki | grep -o 'razem' | sort -u
# oczekiwane: razem
```

### Przepis 2: fraza w niewłaściwym języku daje zero

```bash przepis
danaco-assets szukaj postac --rodzaj 3d
# oczekiwane: Brak wynikow.
```

### Przepis 3: ta sama fraza po angielsku daje modele

```bash przepis
danaco-assets szukaj character --rodzaj 3d --json | jq -e '.liczba > 0' > /dev/null && echo znaleziono-modele
# oczekiwane: znaleziono-modele
```

### Przepis 4: „czy to już mamy” przed dodaniem zależności

```bash przepis
danaco-assets szukaj wykres --rodzaj biblioteka --limit 0 | grep -E '^biblioteka +react:' | grep -o 'react:recharts' | sort -u
# oczekiwane: react:recharts
```

### Przepis 5: karta pakietu i niezgodność peerDependencies

`@tremor/react` deklaruje `react@^18.0.0`, a półka ma React 19.

```bash przepis
bash "$SKILL_DIR/scripts/ocen-pakiet.sh" react:@tremor/react | grep '^peer:'
# oczekiwane: react@^18.0.0
```

### Przepis 6: obejście przez manifesty

```bash przepis
sh "$SKILL_DIR/scripts/zasoby-szukaj.sh" recharts | grep -o 'react:recharts' | sort -u
# oczekiwane: react:recharts
```

### Przepis 7: pokrycie polskich liter w kroju

```bash przepis
B=/danaco-nexus/danaco-programs/assets/web/kroje/google
"$SKILL_DIR/scripts/pokrycie-glifow.py" "$B/spacegrotesk/SpaceGrotesk[wght].ttf" --tekst "Zażółć Nexus" | grep -E 'polskie litery'
# oczekiwane: polskie litery: 18/18  komplet
```

### Przepis 8: krój bez polskich liter jest odrzucany kodem 1

```bash przepis
B=/danaco-nexus/danaco-programs/assets/web/kroje/google
"$SKILL_DIR/scripts/pokrycie-glifow.py" "$B/42dotsans/42dotSans[wght].ttf" > wynik.txt || echo "kod: $?"
grep -E 'polskie litery' wynik.txt
# oczekiwane: kod: 1
# oczekiwane: polskie litery: 0/18
```

### Przepis 9: arkusz pary krojów z osiami nagłówka

```bash przepis
B=/danaco-nexus/danaco-programs/assets/web/kroje/google
bash "$SKILL_DIR/scripts/arkusz-pary.sh" para.png "$B/fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf" "$B/instrumentsans/InstrumentSans[wdth,wght].ttf" "Pracownia Ceramiki" '#efe6d8' '#2b1d16' "wght=600,opsz=96,SOFT=100,WONK=0"
magick identify para.png | grep -o '1600x860'
# oczekiwane: arkusz: para.png
# oczekiwane: 1600x860
```

Po uruchomieniu obejrzyj `para.png` narzędziem Read: ogonki, cudzysłów, wysokość x, długość wiersza.

### Przepis 10: kontrola zestawu wykrywa mieszanie ikon

```bash przepis
mkdir -p proj/ikony
danaco-icon svg lucide:house --rozmiar 24 --wyjscie proj/ikony/dom.svg
danaco-icon svg lucide:bell --rozmiar 24 --wyjscie proj/ikony/dzwonek.svg
{ "$SKILL_DIR/scripts/sprawdz-zestaw.py" proj || true; } | tail -1
danaco-icon svg mdi:home --rozmiar 24 --wyjscie proj/ikony/mdi.svg
{ "$SKILL_DIR/scripts/sprawdz-zestaw.py" proj || true; } | tail -1
# oczekiwane: ZGODNY
# oczekiwane: NIEZGODNY (2)
```

### Przepis 11: arkusz zdjęć kandydatów

```bash przepis
bash "$SKILL_DIR/scripts/arkusz-zdjec.sh" zdjecia.png Tq4YjCa2BSc 5HRCkrSs9Dk uk6s_niKhmE
# oczekiwane: arkusz: zdjecia.png (3 zdjęć)
```

### Przepis 12: instalacja biblioteki z półki do własnego projektu

```bash przepis-bez-uruchomienia
# powód: instaluje pakiety w katalogu projektu wskazanym zmienną PROJEKT i korzysta z magazynu pnpm
mkdir -p "$PROJEKT" && cd "$PROJEKT" && pnpm init
V=$(jq -r '.pozycje[]|select(.id=="react:recharts").wersja' /danaco-nexus/danaco-programs/assets/web-biblioteki/manifest.json)
pnpm add "recharts@$V" react@19.3.0 react-dom@19.3.0 --prefer-offline
```

### Przepis 13: szukaj po kategorii

Najpierw drzewo, potem wąskie wyszukiwanie w jednej podkategorii.

```bash przepis
danaco-assets kategorie ikony biznes-i-finanse | grep -o 'pieniadze' | sort -u
danaco-assets szukaj bank --rodzaj ikony --kategoria biznes-i-finanse --podkategoria pieniadze --json | jq -e '.liczba > 0' > /dev/null && echo znaleziono-w-kategorii
# oczekiwane: pieniadze
# oczekiwane: znaleziono-w-kategorii
```

### Przepis 14: arkusz z numerami

Arkusz gradientów z numerami: plik `.webp` do obejrzenia narzędziem Read i plik `.json` z listą numer, identyfikator, ścieżka.
Gotowy arkusz leży w `zasoby/kategorie/arkusze/`; bez prawa zapisu nowy powstaje w `$TMPDIR/arkusze-zasobow/`.

```bash przepis
danaco-assets arkusz tla-i-wzory gradienty chlodne --strona 1 > wynik.txt
grep -o 'arkusz-gradienty-chlodne-1.webp' wynik.txt | head -1
J=$(grep -o '/[^ ]*chlodne-1\.webp' wynik.txt | head -1 | sed 's/webp$/json/')
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(len(d['pozycje']), d['pozycje'][0]['numer'])" "$J"
# oczekiwane: arkusz-gradienty-chlodne-1.webp
# oczekiwane: 100 1
```

## Biblioteki, szablony i multimedia

Ocena biblioteki npm (peerDependencies, ciężar, typy, spójność, instalacja bez sieci):
`references/npm-library-evaluation.md`. Ocena szablonu i kopiowanie 3D, Lottie, dźwięku:
`references/templates-and-multimedia.md`. Zasady: jedna biblioteka na zadanie, `--prefer-offline` (nie
`--offline`), wersje z manifestu, po szablonie usuń treści demo.

## Typowe błędy narzędzia

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Brak wynikow.” | zła forma rodzaju (`ikona`, `kroje`), język, zbyt długa fraza | rodzaj z tabeli, drugi język, jedno słowo |
| `statystyki` pokazuje `razem 0` | rozjazd ścieżek manifestów | `scripts/zasoby-szukaj.sh`, zgłoś w raporcie |
| `[WARN] Issues with peer dependencies` | biblioteka bez wsparcia dla React 19 | inny kandydat albo test |
| `Failed to resolve ... in package mirror` | `--offline` albo brak wersji | `pnpm add pakiet@WERSJA --prefer-offline` |
| szablony „znikły” | archiwalne ukryte | `--wszystkie` |

## Lista kontrolna przed oddaniem zestawu

- [ ] Karta zestawu wyprowadzona z idei; trzy pytania (zamiana nazwy, zdanie idei, jeden głos) zaliczone.
- [ ] Każdy arkusz obejrzany narzędziem Read; wybór ma powód w jednym zdaniu.
- [ ] Krój: 18/18 polskich liter na pliku z projektu; para, nie pojedynczy krój; WOFF2 po instancji i podzbiorze.
- [ ] Ikony z jednego zestawu, jedna grubość i siatka (`sprawdz-zestaw.py` = ZGODNY).
- [ ] Zdjęcia w wariantach AVIF/WebP/JPG, hero do 200 KB, plik opisu `.txt` obok.
- [ ] W projekcie tylko kopie; nic nie zmieniono w `/danaco-nexus/danaco-programs/assets`.
- [ ] Wybory zapisane w `docs/zasoby.md`; pliki próbne z `$TMPDIR` usunięte.

## Pliki paczki

- `references/workflow.md`: sięgnij na początku zadania z obrazami, ikonami lub pismem; kolejność
  siedmiu kroków i decyzje na krawędziach.
- `references/selection-for-concept.md`: sięgnij po sformułowaniu idei; karta zestawu, tabela charakteru marki
  i filtrów, test koncepcji zestawu.
- `references/typefaces-pairs-and-glyphs.md`: sięgnij przy wyborze pisma; para krojów, pokrycie glifów, skala,
  pomiary podzbiorów WOFF2.
- `references/icons-single-style.md`: sięgnij przy wyborze ikon; pomiar zestawów (grubość, siatka), dobór do
  idei, test jednego głosu.
- `references/photos-illustrations-textures.md`: sięgnij przy zdjęciach, ilustracjach, tłach, 3D i Lottie;
  kryteria wyboru, pomiary AVIF/WebP, podmiana koloru w SVG.
- `references/numbered-contact-sheet.md`: sięgnij przed wyborem ikony, emoji 3D, kroju, ilustracji, tła, wzoru, tekstury
  albo szablonu e-maila z kategorii; jak czytać arkusz i plik `.json`, co znaczy „brak podglądu”.
- `references/contact-sheet-evaluation.md`: sięgnij po zbudowaniu arkusza; pytania i progi odrzucenia.
- `references/common-agent-mistakes.md`: sięgnij przed oddaniem lub gdy wynik jest „jakiś zwykły”.
- `references/example-ceramics-studio.md`: sięgnij, gdy chcesz zobaczyć cały przepływ z liczbami.
- `references/npm-library-evaluation.md`: sięgnij przy wyborze biblioteki npm z półki.
- `references/templates-and-multimedia.md`: sięgnij przy szablonie strony, modelu 3D, animacji lub dźwięku.
- `scripts/pokrycie-glifow.py`, `scripts/arkusz-pary.sh`, `scripts/arkusz-zdjec.sh`,
  `scripts/sprawdz-zestaw.py`: narzędzia z tabeli „Narzędzia paczki”.
- `scripts/ocen-pakiet.sh`, `scripts/zasoby-szukaj.sh`: karta biblioteki i obejście przez manifesty.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `SKILL.md`
