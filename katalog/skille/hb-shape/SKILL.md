---
name: hb-shape
description: "Pokazuje, jak krój pisma naprawdę składa tekst w silniku HarfBuzz 12.3 (tym samym, którego używają Chrome, Firefox i LibreOffice): które glify wybrał, z jakim kerningiem, czy zadziałały ligatury i cechy OpenType (ss01, zero, tnum), czy polskie litery są gotowymi glifami, czy brakuje znaku (.notdef). Wynik tekstowy albo JSON z szerokościami. Używaj zawsze, gdy trzeba sprawdzić kerning i ligatury napisu logotypu, pokrycie polskich znaków przed wyborem kroju, działanie cechy OpenType po podzbiorze lub zamrożeniu, albo policzyć szerokość napisu bez renderowania. Obraz próbki: hb-view; zmiana pliku kroju: pyftsubset, fontforge."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/hb-shape); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0567
  program: hb-shape
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "12.3.2"
---

# hb-shape — co silnik kształtowania robi z tekstem

`hb-shape` zamienia tekst na listę glifów z przesunięciami dokładnie tak, jak zrobi to przeglądarka
i większość systemów. Nie rysuje obrazu, więc nie da się go oszukać ładnym podglądem: brak litery,
litera złożona z bazy i akcentu, nieaktywna ligatura czy brak kerningu są widoczne wprost w wyniku.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| czy krój ma polskie litery jako gotowe glify, czy brakuje znaku | **hb-shape** |
| kerning i ligatury napisu logotypu, działanie `ss01`, `zero`, `tnum` | **hb-shape** |
| szerokość napisu w jednostkach kroju lub pikselach (czy zmieści się w przycisku) | **hb-shape** `--output-format=json` |
| obraz próbki PNG, SVG, PDF, napis logotypu jako krzywe | `hb-view` |
| przycięcie kroju do znaków | `pyftsubset` (WOFF2), `hb-subset` (TTF/OTF) |
| dorysowanie brakującej litery, eksport glifu do SVG | `fontforge` |
| kontrola jakości całego pliku kroju (ponad 100 testów) | `fontspector` |

## Miejsce w ścieżce logo

Krok 4 (logotyp słowny z prawdziwego kroju): wejściem jest plik TTF/OTF wybrany przez `kroje-szukaj`
i tekst logotypu; `hb-shape` sprawdza, czy pary liter mają kerning, czy ligatury (`fi`, `fl`) są
pożądane i czy polskie litery są gotowymi glifami. Wynikiem jest decyzja o `--features` i `--variations`,
z którymi `hb-view --output-format=svg` wyrenderuje napis jako krzywe. Rysowanie liter ręcznie w kodzie
SVG nie zastępuje tej ścieżki — traci kerning i metryki projektanta kroju.

## Jak czytać wynik

`[T=0+612|a=1+546|oacute=4+557]` to `nazwa_glifu=klaster+przesunięcie_w_poziomie`; `@dx,dy` oznacza
przesunięcie glifu (akcent osadzony na kotwicy). Jednostki to jednostki kroju (`unitsPerEm`, zwykle
1000 albo 2048), chyba że podasz `--font-size` — wtedy piksele zaokrąglone do całości.

| Wynik | Znaczenie |
|---|---|
| `oacute`, `lslash`, `zdotaccent` | gotowy glif polskiej litery — działa wszędzie |
| `C` + `acutecomb@-508,162` | litera składana z bazy i akcentu — przeglądarka tak, PDF i Office często nie |
| `acutecomb=0+0` bez `@` | akcent bez kotwicy, stoi obok litery — brak w praktyce |
| `.notdef` (z `--no-glyph-names`: glif `0`) | znaku nie ma w kroju |
| `fi=0+633` (mniej glifów niż znaków) | zadziałała ligatura |

## Najważniejsze opcje (`hb-shape --help-all`)

| Opcja | Znaczenie |
|---|---|
| `--features=-kern`, `--features=ss01,zero` | wyłącz kerning, włącz cechy OpenType (lista po przecinku) |
| `--variations=wght=700` | oś kroju zmiennego |
| `--font-size=48` | wynik w pikselach zamiast jednostek kroju |
| `--output-format=json` | JSON (`g`, `cl`, `dx`, `dy`, `ax`, `ay`) do liczenia |
| `--no-glyph-names` | numery glifów zamiast nazw (`0` = `.notdef`) |
| `--show-extents` | prostokąt glifu `<x,y,szer,wys>` |
| `--no-positions`, `--ned` | sama sekwencja glifów — wygodna do porównań |
| `-u U+0104,U+0301` | wejście jako punkty kodowe |
| `--text-file=plik` | tekst z pliku, każdy wiersz kształtowany osobno |
| `--language=pl` | język dla `locl` (domyślnie z `$LANG`) |

## Przepisy

Przepisy kopiują krój IBM Plex Serif z biblioteki krojów serwera.

### 1. Polskie litery i brakujący znak

Liczba `.notdef` w wyniku to liczba brakujących znaków — bez oglądania obrazu.

```bash przepis
# opcja-spoza-pomocy: --no-positions — hb-shape --help-all
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
hb-shape --no-positions kroj.ttf "Zażółć gęślą jaźń"
echo "brak: $(hb-shape -u U+0104,U+0119,U+1F600 kroj.ttf | grep -o '\.notdef' | wc -l)"
# oczekiwane: [Z=0|a=1|zdotaccent=2|oacute=3|lslash=4|cacute=5
# oczekiwane: brak: 1
```

Gdy krój ma litery z kombinacji bazy i akcentu, zobaczysz `C|acutecomb@…` — HarfBuzz złożył literę
sam, a podgląd `hb-view` wygląda poprawnie. Do druku i dokumentów biurowych traktuj to jak brak.

### 2. Kerning napisu logotypu

Porównaj przesunięcia z kerningiem i bez; różnica w parze `Ta` mówi, że krój ją kernuje.

```bash przepis
# opcja-spoza-pomocy: --features — hb-shape --help-all
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
hb-shape kroj.ttf "Tarnów"
hb-shape --features=-kern kroj.ttf "Tarnów"
# oczekiwane: [T=0+612|a=1+546
# oczekiwane: [T=0+652|a=1+546
```

`T` traci 40 jednostek (4% em) przed `a`; para `ów` też jest kernowana (557 zamiast 564). Pary
z zerową różnicą w napisie z wersalikami (`AV`, `To`, `LT`) zostaw do ręcznej korekty w `inkscape`.

### 3. Ligatury i cechy OpenType

```bash przepis
# opcja-spoza-pomocy: --features — hb-shape --help-all
# opcja-spoza-pomocy: --no-positions — hb-shape --help-all
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
hb-shape --no-positions kroj.ttf "fifl"
hb-shape --no-positions --features=-liga kroj.ttf "fifl"
hb-shape --no-positions --features=zero,ss01 kroj.ttf "0a"
hb-shape --no-positions --features=smcp kroj.ttf "a"
# oczekiwane: [fi=0|fl=2]
# oczekiwane: [f=0|i=1|f=2|l=3]
# oczekiwane: [zero.alt01=0|a.alt01=1]
# oczekiwane: [a=0]
```

`smcp` nie istnieje w tym kroju — HarfBuzz milczy i daje zwykłe `a`. Listę dostępnych cech odczytaj
z `ttx -t GSUB -o - kroj.ttf | grep -o 'FeatureTag value="[a-z0-9]*"' | sort -u`.

### 4. Szerokość napisu bez renderowania

Suma `ax` z JSON to szerokość w jednostkach kroju; z `--font-size` — w pikselach.

```bash przepis
# opcja-spoza-pomocy: --features — hb-shape --help-all
# opcja-spoza-pomocy: --output-format — hb-shape --help-all
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
for cechy in kern -kern; do
  hb-shape --output-format=json --features=$cechy kroj.ttf "Tarnów" |
    grep -o '"ax":[0-9-]*' | cut -d: -f2 | awk -v c=$cechy '{s+=$1} END {print c": "s}'
done
# oczekiwane: kern: 3574
# oczekiwane: -kern: 3621
```

Przy `--font-size=16` każde przesunięcie jest zaokrąglane osobno — licz w jednostkach kroju
i przelicz na końcu: `px = suma × rozmiar / unitsPerEm` (IBM Plex: 1000, Inter: 2048).

### 5. Grubość kroju zmiennego zmienia kerning

```bash przepis
# opcja-spoza-pomocy: --variations — hb-shape --help-all
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" figtree.ttf
hb-shape figtree.ttf "AV"
hb-shape --variations=wght=900 figtree.ttf "AV"
# oczekiwane: [A=0+632|V=1+681]
# oczekiwane: [A=0+639|V=1+750]
```

Logotyp w grubości 900 ma inne odstępy niż w 400 — sprawdzaj kerning w docelowej grubości, a tę samą
wartość `--variations` podaj potem `hb-view`.

## Pułapki

- WOFF i WOFF2 nie są czytane (`Failed loading font face`, kod 2) — sprawdzaj TTF/OTF przed kompresją
  albo rozpakuj: `fonttools ttLib.woff2 decompress kroj.woff2 -o kroj.ttf`.
- Nazwa pliku kroju zmiennego (`Figtree[wght].ttf`) musi być w cudzysłowie — inaczej powłoka
  potraktuje nawiasy jako wzorzec.
- Nieistniejąca cecha (`--features=smcp`, `onum`) nie daje błędu ani ostrzeżenia — porównaj wynik
  z wywołaniem bez cechy.
- `-u U+0043,U+0301` daje `Cacute`, bo HarfBuzz normalizuje wejście — do sprawdzenia składania
  akcentu bierz krój bez litery „Ć”, nie sztuczne wejście.
- Bez `--font-size` wynik jest w jednostkach kroju; z `--font-size` liczby są zaokrąglone i suma
  szerokości się rozjeżdża.
- Każdy wiersz `--text-file` jest kształtowany osobno — napis wielowierszowy podawaj jako jeden wiersz.
- `--language` domyślnie wynika z `$LANG`; przy cechach `locl` (np. polskie kreskowanie „ó”
  w niektórych krojach) podaj `--language=pl` jawnie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hb-shape` · danaco-id-0567 · plik `SKILL.md`
