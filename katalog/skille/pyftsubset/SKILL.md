---
name: pyftsubset
description: "Przycina krój pisma do potrzebnych znaków i cech OpenType i zapisuje go od razu jako WOFF2, WOFF albo TTF/OTF (fontTools 4.66 z brotli) — obowiązkowy krok przed publikacją kroju na stronie Danaco. Używaj zawsze, gdy trzeba przygotować font na stronę WWW, zmniejszyć plik kroju do polskiego zestawu znaków, zrobić WOFF2 z TTF, zachować cechy tnum, ss01 lub zero po podzbiorze, sprawdzić, czy krój pokrywa treść strony, albo zatrzymać budowę przy brakującym znaku, także gdy użytkownik mówi tylko „zoptymalizuj fonty”. Znaki liczone z wyrenderowanej strony: glyphhanger; instancja kroju zmiennego: fonttools varLib.instancer albo hb-subset."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/pyftsubset, środowisko kod/narzedzia/fonttools z brotli); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0598
  program: pyftsubset
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "fontTools 4.66.0"
---

# pyftsubset — krój na stronę: podzbiór i WOFF2

Pełny krój tekstowy waży 100–900 KB, a polska strona potrzebuje zwykle 150–250 glifów. `pyftsubset`
zostawia tylko wskazane znaki (z glifami potrzebnymi do ligatur i akcentów), wybrane cechy OpenType
i zapisuje wynik od razu jako WOFF2 (kompresja brotli). Rejestr oznacza go jako obowiązkowy dla
projektów web: krój bez podzbioru psuje LCP strony.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| WOFF2 z polskim zestawem znaków na stronę, budżet 10–30 KB na plik | **pyftsubset** |
| zachowanie cech `tnum`, `ss01`, `zero`, `case` po podzbiorze | **pyftsubset** `--layout-features+=…` |
| kontrola, czy krój pokrywa treść strony (HTML, teksty z CMS) | **pyftsubset** + `scripts/pokrycie.py` |
| znaki zebrane z wyrenderowanej strony w Chrome, `unicode-range` | `glyphhanger` (woła `pyftsubset` pod spodem) |
| szybki podzbiór TTF/OTF bez kompresji, instancja osi w jednym kroku | `hb-subset` |
| jedna grubość z kroju zmiennego | `fonttools varLib.instancer`, potem **pyftsubset** |
| cechy OpenType na stałe dla Worda i PowerPointa | `pyftfeatfreeze` |

## Najważniejsze opcje (`pyftsubset --help`)

| Opcja | Znaczenie |
|---|---|
| `--unicodes=U+0020-007E,…`, `--unicodes-file=` | punkty kodowe i zakresy |
| `--text="…"`, `--text-file=plik` | znaki z tekstu (plik czytany dosłownie, ze znacznikami HTML) |
| `--flavor=woff2`, `--flavor=woff` (`--with-zopfli`) | format wyjścia; bez `--flavor` TTF/OTF |
| `--output-file=plik` | wynik (domyślnie `kroj.subset.ttf` obok źródła) |
| `--layout-features+=tnum,ss01`, `--layout-features='*'` | dodaj cechy do domyślnego zestawu / zachowaj wszystkie |
| `--no-hinting` | usuń hinting TrueType (mniejszy plik, gorszy obraz 9–14 px na Windows) |
| `--glyph-names` | zachowaj nazwy glifów (domyślnie `post` 3.0, bez nazw) |
| `--no-ignore-missing-unicodes` | błąd zamiast cichego pominięcia brakującego znaku |
| `--name-IDs='*'`, `--drop-tables+=DSIG` | które wpisy `name` zostają / dodatkowe tabele do usunięcia |
| `--desubroutinize` | rozwinięcie podprogramów CFF (czasem lepsza kompresja WOFF2 dla OTF) |

Zakres polski z typografią: `U+0020-007E,U+00A0,U+00D3,U+00F3,U+0104-0107,U+0118-0119,U+0141-0144,`
`U+015A-015B,U+0179-017C,U+2013-2014,U+201D-201E,U+2026` (łacina, twarda spacja, ĄĆĘŁŃÓŚŹŻ,
półpauza, pauza, „ ” i wielokropek). Dla sklepów dopisz `U+20AC` (€) i `U+00D7` (×).

## Przepisy

Przepisy kopiują kroje z biblioteki krojów serwera.

### 1. Polski WOFF2 na stronę

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
PL="U+0020-007E,U+00A0,U+00D3,U+00F3,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2013-2014,U+201D-201E,U+2026"
pyftsubset plex.ttf --unicodes="$PL" --flavor=woff2 --output-file=plex-pl.woff2
echo "$(stat -c %s plex.ttf) -> $(stat -c %s plex-pl.woff2) B, sygnatura $(head -c 4 plex-pl.woff2)"
# oczekiwane: 163068 -> 13540 B, sygnatura wOF2
```

Ostrzeżenie `meta NOT subset; don't know how to subset; dropped` jest nieszkodliwe (metadane językowe).

### 2. Cechy OpenType znikają bez ostrzeżenia

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
pyftsubset plex.ttf --text="0123456789a" --flavor=woff2 --output-file=domyslne.woff2
pyftsubset plex.ttf --text="0123456789a" --layout-features+=zero,ss01 --flavor=woff2 --output-file=z-cechami.woff2
for f in domyslne z-cechami; do
  echo "$f: $(ttx -q -t GSUB -o - $f.woff2 | grep -o 'FeatureTag value="[a-z0-9]*"' | cut -d'"' -f2 | sort -u | tr '\n' ' ')"
done
# oczekiwane: domyslne: dnom frac numr
# oczekiwane: z-cechami: dnom frac numr ss01 zero
```

Domyślny zestaw (m.in. `kern`, `liga`, `calt`, `frac`, `locl`, `mark`) nie obejmuje `tnum`, `onum`,
`case`, `zero`, `ssNN`, `cvNN`, `smcp`. Gdy CSS ma `font-variant-numeric: tabular-nums` albo
`font-feature-settings: "ss01"`, dopisz cechy — inaczej kolumny cyfr i wariant marki znikną po cichu.

### 3. Czy krój pokrywa treść strony

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
cat > strona.html <<'H'
<html><body><h1>Cena: 1 299,00 zł — „promocja” → 50% taniej</h1><p>Zażółć gęślą jaźń&nbsp;…</p></body></html>
H
PL="U+0020-007E,U+00A0,U+00D3,U+00F3,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2013-2014,U+201D-201E,U+2026"
pyftsubset plex.ttf --unicodes="$PL" --flavor=woff2 --output-file=plex-pl.woff2
"$SKILL_DIR/scripts/pokrycie.py" plex-pl.woff2 strona.html || echo "kod: $?"
# oczekiwane: braków w kroju: 1
# oczekiwane: U+2192
```

Strzałki „→” nie ma w zakresie — dopisz `U+2192` albo zamień ją w treści na ikonę SVG. Uruchamiaj
skrypt w budowie strony po każdej zmianie treści; kod 1 zatrzyma wdrożenie.

### 4. Błąd zamiast cichego braku

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
pyftsubset plex.ttf --text="Tarnów 中" --output-file=a.ttf && echo "bez kontroli: plik powstał"
pyftsubset plex.ttf --text="Tarnów 中" --no-ignore-missing-unicodes --output-file=b.ttf 2>&1 | tail -1 || true
# oczekiwane: bez kontroli: plik powstał
# oczekiwane: MissingUnicodesSubsettingError: ['U+4E2D']
```

Krój nie ma „中” — domyślnie `pyftsubset` pomija go po cichu, a przeglądarka podstawi znak z innego
kroju. W budowie z listą znaków z CMS-a włącz `--no-ignore-missing-unicodes`.

### 5. Krój zmienny: najpierw grubość, potem podzbiór

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" figtree.ttf
PL="U+0020-007E,U+00A0,U+00D3,U+00F3,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C"
pyftsubset figtree.ttf --unicodes="$PL" --flavor=woff2 --output-file=zmienny.woff2
fonttools varLib.instancer figtree.ttf wght=700 -q -o figtree-700.ttf
pyftsubset figtree-700.ttf --unicodes="$PL" --flavor=woff2 --output-file=figtree-700.woff2
echo "zmienny $(stat -c %s zmienny.woff2) B, 700: $(stat -c %s figtree-700.woff2) B"
# oczekiwane: zmienny 12
# oczekiwane: 700: 69
```

Zmienny Figtree z polskim zestawem: ok. 12,6 KB, statyczna grubość 700: ok. 7 KB. Strona z jedną lub
dwiema grubościami — pliki statyczne; trzy i więcej albo animowana grubość — jeden plik zmienny.

## Wdrożenie wyniku

```css
@font-face {
  font-family: "Figtree";
  src: url("/fonty/figtree-700.woff2") format("woff2");
  font-weight: 700; font-display: swap;
}
```

Krój pierwszego ekranu wczytaj z wyprzedzeniem: `<link rel="preload" href="/fonty/figtree-700.woff2"
as="font" type="font/woff2" crossorigin>` — bez `crossorigin` przeglądarka pobierze plik dwa razy.
Nie dziel polskiego tekstu na `unicode-range` latin i latin-ext: polskie litery leżą w latin-ext,
więc strona i tak pobierze oba pliki.

## Pułapki

- Bez `--output-file` wynik trafia obok źródła jako `kroj.subset.ttf`; w katalogu zasobów serwera
  (tylko do odczytu) zapis się nie uda — zawsze podawaj `--output-file` w katalogu projektu.
- `--text-file` z pliku HTML bierze też znaki znaczników (`<`, `=`, litery nazw tagów) — do treści
  stron użyj `glyphhanger` albo wyciągnij sam tekst; skrypt `pokrycie.py` robi to przy kontroli.
- Wynik bez `--glyph-names` nie ma nazw glifów — `hb-shape` po rozpakowaniu pokaże `gid117`.
- `hb-shape` i `hb-view` nie czytają WOFF/WOFF2; do kontroli kształtowania zrób dodatkowo TTF albo
  rozpakuj `fonttools ttLib.woff2 decompress`.
- `--no-hinting` zmniejsza polski IBM Plex Serif w WOFF2 z 13,5 do 10,0 KB, ale tekst w małych stopniach
  na Windows jest mniej ostry — na strony to zwykle dobra wymiana, do dokumentów biurowych nie.

## Pliki paczki

- `scripts/pokrycie.py` — znaki z plików tekstu i HTML, których brakuje w kroju (przepis 3); użyj po
  podzbiorze i przy każdej zmianie treści strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyftsubset` · danaco-id-0598 · plik `SKILL.md`
