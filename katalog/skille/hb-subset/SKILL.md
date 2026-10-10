---
name: hb-subset
description: "Przycina krój pisma do wskazanych znaków, glifów i cech OpenType oraz instancjonuje krój zmienny (stała grubość albo zawężony zakres osi) silnikiem HarfBuzz 12.3 — w milisekundach, wynik TTF lub OTF. Używaj zawsze, gdy trzeba szybko zrobić podzbiór kroju z polskimi znakami, lekki krój do aplikacji, PDF lub dalszego przetwarzania, wyciąć jedną grubość z kroju zmiennego albo zawęzić oś wght przed publikacją, także gdy użytkownik mówi tylko o zmniejszeniu fontu. WOFF2 na stronę w jednym kroku: pyftsubset; podzbiór liczony z treści strony: glyphhanger."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/hb-subset); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0568
  program: hb-subset
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "12.3.2"
---

# hb-subset — podzbiór i instancja kroju w HarfBuzz

`hb-subset` zostawia w kroju tylko wskazane znaki (z glifami potrzebnymi do ich złożenia przez
GSUB) i wybrane cechy OpenType, a krój zmienny potrafi od razu zamienić na statyczny albo zawęzić
zakres osi. Jest wielokrotnie szybszy od `pyftsubset` (7 ms na IBM Plex Serif), ale zapisuje
wyłącznie surowy TTF/OTF.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| podzbiór TTF/OTF z polskimi znakami do aplikacji, PDF, dalszej obróbki | **hb-subset** |
| jedna grubość z kroju zmiennego albo zawężenie `wght=400:700` | **hb-subset** `--variations` (albo `fonttools varLib.instancer`) |
| podzbiór od razu jako WOFF2 albo WOFF na stronę | `pyftsubset --flavor=woff2` |
| znaki faktycznie użyte na stronie HTML, `unicode-range` do CSS | `glyphhanger` |
| sprawdzenie wyniku: polskie litery, cechy, `.notdef` | `hb-shape` |

## Najważniejsze opcje (`hb-subset --help-all`)

| Opcja | Znaczenie |
|---|---|
| `-u`, `--unicodes=U+20-7E,U+104-107` | punkty kodowe i zakresy; `--unicodes-=…` odejmuje |
| `-t`, `--text=…`, `--text-file=plik` | znaki z tekstu |
| `--layout-features='*'` lub `--layout-features+=tnum,ss01` | cechy OpenType do zachowania (domyślnie tylko podstawowy zestaw) |
| `--variations="wght=700"`, `"wght=400:700"`, `"wdth=drop"` | instancja lub zawężenie osi kroju zmiennego |
| `--glyph-names` | zachowaj nazwy glifów (domyślnie znikają — `hb-shape` pokazuje wtedy `gid53`) |
| `--no-hinting` | usuń hinting TrueType (mniejszy plik, gorszy obraz na Windows w małych stopniach) |
| `--drop-tables=DSIG,…`, `--passthrough-tables` | usuń wskazane tabele / zachowaj nieznane |
| `--retain-gids` | nie przenumerowuj glifów (gdy coś odwołuje się do numerów) |
| `-o`, `--output-file=plik` | wynik; bez `-o` binarnie na standardowe wyjście |

Zakres polski do `--unicodes`: `U+20-7E,U+A0,U+D3,U+F3,U+104-107,U+118-119,U+141-144,U+15A-15B,U+179-17C`
(podstawowa łacina, twarda spacja, Óó i ĄąĆćĘęŁłŃńŚśŹźŻż). Dopisz cudzysłowy i myślniki
`U+2013-2014,U+201D-201E,U+2026`, jeśli tekst ma typografię polską.

## Przepisy

Przepisy kopiują kroje z biblioteki krojów serwera.

### 1. Polski podzbiór i kontrola wyniku

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
PL="U+20-7E,U+A0,U+D3,U+F3,U+104-107,U+118-119,U+141-144,U+15A-15B,U+179-17C"
hb-subset kroj.ttf --unicodes="$PL" --glyph-names -o kroj-pl.ttf
echo "rozmiar: $(stat -c %s kroj.ttf) -> $(stat -c %s kroj-pl.ttf)"
hb-shape kroj-pl.ttf "Zażółć €" | grep -o 'zdotaccent\|lslash\|\.notdef' | sort | uniq -c
# opcja-spoza-pomocy: --unicodes — hb-subset --help-all
# opcja-spoza-pomocy: --glyph-names — hb-subset --help-all
# oczekiwane: rozmiar: 163068 -> 38424
# oczekiwane: 1 .notdef
```

`€` nie było w zakresie, więc w podzbiorze go nie ma — dopisz każdy znak, który pojawi się w treści.

### 2. Cechy OpenType znikają po cichu

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
hb-subset kroj.ttf --text="0a" --glyph-names -o domyslne.ttf
hb-subset kroj.ttf --text="0a" --glyph-names --layout-features='*' -o wszystkie.ttf
hb-shape --no-positions --features=zero,ss01 domyslne.ttf "0a"
hb-shape --no-positions --features=zero,ss01 wszystkie.ttf "0a"
# opcja-spoza-pomocy: --text — hb-subset --help-all
# opcja-spoza-pomocy: --glyph-names — hb-subset --help-all
# opcja-spoza-pomocy: --layout-features — hb-subset --help-all
# oczekiwane: [zero=0|a=1]
# oczekiwane: [zero.alt01=0|a.alt01=1]
```

Domyślny podzbiór wyrzuca `zero`, `ss01`–`ss05`, `tnum`, `smcp`. Gdy CSS albo projekt używa cechy
(`font-variant-numeric: tabular-nums`, wariant marki `ss01`), zachowaj ją `--layout-features+=tnum,ss01`;
`'*'` zachowuje wszystkie, ale zwiększa plik (polski zestaw IBM Plex Serif: ok. 38,4 → 41,5 KB).

### 3. Jedna grubość albo zawężona oś kroju zmiennego

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" figtree.ttf
PL="U+20-7E,U+D3,U+F3,U+104-107,U+118-119,U+141-144,U+15A-15B,U+179-17C"
hb-subset figtree.ttf --unicodes="$PL" --variations="wght=700" -o figtree-700.ttf
hb-subset figtree.ttf --unicodes="$PL" --variations="wght=400:700" -o figtree-400-700.ttf
echo "fvar w statycznym: $(ttx -l figtree-700.ttf | grep -c fvar || true)"
ttx -t fvar -o - figtree-400-700.ttf | grep -o '<M[a-z]*Value>[0-9.]*' | tr '\n' ' '
# opcja-spoza-pomocy: --unicodes — hb-subset --help-all
# opcja-spoza-pomocy: --variations — hb-subset --help-all
# oczekiwane: fvar w statycznym: 0
# oczekiwane: <MinValue>400.0 <MaxValue>700.0
```

Statyczna grubość ma 13,7 KB, zakres 400–700 — 22,4 KB (pełny krój zmienny 62,7 KB). Strona z dwiema
grubościami: dwa pliki statyczne; trzy i więcej: jeden zmienny z zawężoną osią.

### 4. Nazwa `.woff2` nie zmienia formatu

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf kroj.ttf
hb-subset kroj.ttf --text="Tarnów " -o naglowek.woff2
head -c 4 naglowek.woff2 | od -An -c | tr -d ' '
pyftsubset kroj.ttf --text="Tarnów " --flavor=woff2 --output-file=naglowek-web.woff2
head -c 4 naglowek-web.woff2
# opcja-spoza-pomocy: --text — hb-subset --help-all
# oczekiwane: \0001\0\0
# oczekiwane: wOF2
```

`hb-subset` zawsze zapisuje surowy TTF (sygnatura `00 01 00 00`), także z rozszerzeniem `.woff2`;
przeglądarka takiego pliku nie przyjmie jako WOFF2. Na stronę rób podzbiór `pyftsubset --flavor=woff2`
albo skompresuj wynik `fonttools ttLib.woff2 compress`.

## Pułapki

- Spacja to też znak: `--text="Tarnów"` bez spacji daje `.notdef` w miejscu odstępu.
- Domyślnie znikają nazwy glifów (`post` w wersji 3) — `hb-shape` pokazuje `gid53`; do kontroli
  i pracy w `fontforge` dodaj `--glyph-names`.
- Brakujący znak źródła nie daje ostrzeżenia — sprawdź wynik `hb-shape` na prawdziwym tekście.
- `--variations` z wartością spoza osi jest przycinana do zakresu; zakres osi odczytaj najpierw
  `ttx -t fvar -o - kroj.ttf`.
- `--no-hinting` zmniejsza IBM Plex Serif (podzbiór polski) z 37,8 do 24,7 KB, ale tekst 9–14 px na
  Windows będzie mniej ostry — zostaw hinting dla krojów do dokumentów biurowych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hb-subset` · danaco-id-0568 · plik `SKILL.md`
