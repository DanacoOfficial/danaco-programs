---
name: ttx
description: "Zamienia plik kroju TTF, OTF, WOFF lub WOFF2 na czytelny XML (TTX) i z powrotem (fontTools 4.66 z brotli): lista tabel, zrzut wybranych tabel (name, OS/2, cmap, GSUB, GPOS, fvar), ręczna poprawka metadanych i scalenie poprawionej tabeli z krojem. Używaj zawsze, gdy trzeba sprawdzić nazwę rodziny, wersję, uprawnienia osadzania (fsType), metryki pionowe, osie kroju zmiennego, obecność polskich znaków w cmap albo listę cech OpenType, oraz gdy trzeba zmienić nazwę rodziny po modyfikacji kroju. Podzbiór: pyftsubset; kształty glifów: fontforge; zachowanie tekstu: hb-shape."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/ttx, środowisko kod/narzedzia/fonttools); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0620
  program: ttx
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "fontTools 4.66.0"
---

# ttx — tabele kroju jako XML

Plik kroju to zestaw binarnych tabel (`name` — nazwy i opisy, `OS/2` — grubość, metryki, prawa
osadzania, `cmap` — znaki, `GSUB`/`GPOS` — cechy i kerning, `fvar` — osie). `ttx` zrzuca wybrane
tabele do XML, który da się przeczytać, przeszukać `grep` i poprawić, a potem scala XML z krojem.
To narzędzie do inspekcji i drobnych zmian metadanych, nie do edycji kształtów.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| nazwa, wersja, `fsType`, metryki, osie, cechy, znaki w `cmap` | **ttx** |
| zmiana nazwy rodziny lub pola metadanych po modyfikacji kroju | **ttx** `-m` |
| czy krój jest TrueType (`glyf`), CFF czy zmienny (`fvar`) | **ttx** `-l` |
| podzbiór znaków, WOFF2 na stronę | `pyftsubset` |
| instancja kroju zmiennego, scalenie krojów, `.fea` | `fonttools varLib.instancer`, `fonttools merge`, `fonttools feaLib` |
| jak krój składa tekst (kerning, ligatury, `.notdef`) | `hb-shape` |
| porównanie dwóch wersji kroju z raportem | `diffenator2` |
| edycja konturów | `fontforge`, `fontparts` |

## Najważniejsze opcje (`ttx -h`)

| Opcja | Znaczenie |
|---|---|
| `-l` | lista tabel z długościami — zawsze zaczynaj od niej |
| `-t TAG` (wielokrotnie), `-x TAG` | zrzuć tylko wskazane tabele / wszystkie poza wskazanymi |
| `-o plik`, `-o -` | plik wyjściowy, `-` = standardowe wyjście |
| `-q` | bez komunikatów „Dumping…” (ważne przy `-o -` w potoku) |
| `-m kroj.ttf` | kompilacja: scal tabele z pliku TTX z istniejącym krojem |
| `--flavor woff2`, `--flavor woff` | kompilacja do WOFF/WOFF2 (nie łączy się z `-m`) |
| `-s`, `-g` | osobny plik na tabelę / na glif |
| `-i` | instrukcje TrueType jako hex (mniejszy, szybszy zrzut) |
| `-f` | nadpisz istniejący plik zamiast dopisywać `#1` |
| `-y N` | N-ty krój z kolekcji `.ttc` |

## Przepisy

Przepisy kopiują krój IBM Plex Serif z biblioteki krojów serwera.

### 1. Rodzaj konturów i krój zmienny

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" figtree.ttf
for k in plex.ttf figtree.ttf; do
  echo "$k: $(ttx -l $k | grep -oE ' (glyf|CFF |CFF2|fvar) ' | tr -d ' ' | tr '\n' ' ')"
done
ttx -q -t fvar -o - figtree.ttf | grep -oE '<(AxisTag|MinValue|MaxValue)>[^<]*' | tr '\n' ' '
# oczekiwane: plex.ttf: glyf
# oczekiwane: figtree.ttf: fvar glyf
# oczekiwane: <AxisTag>wght <MinValue>300.0 <MaxValue>900.0
```

`glyf` = kontury TrueType (działa `ttfautohint`), `CFF` = OTF z krzywymi sześciennymi, `fvar` = krój
zmienny (zakres osi sprawdź przed instancją — wartość spoza zakresu jest po cichu przycinana).

### 2. Nazwy i prawa osadzania

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
ttx -q -t name -o - plex.ttf | grep -A1 'nameID="1" platformID="3"' | tail -1
ttx -q -t OS/2 -o - plex.ttf | grep -E 'fsType|usWeightClass|usWinAscent'
# oczekiwane: IBM Plex Serif
# oczekiwane: <fsType value="00000000 00000000"/>
```

nameID 0 — prawa autorskie, 1/2 — rodzina i styl, 4 — pełna nazwa, 5 — wersja, 6 — nazwa PostScript.
`fsType` = 0 oznacza instalowalny (bez ograniczeń osadzania); bit 1 (`…0010`) — zakaz osadzania,
bit 2 — tylko podgląd i druk.

### 3. Nowa nazwa rodziny po modyfikacji kroju

Krój zmieniony, np. przycięty albo z zamrożonymi cechami, dostaje nową nazwę rodziny. Zrzuć `name`,
popraw, scal.

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
ttx -q -t name -o name.ttx plex.ttf
sed 's/IBM Plex Serif/Firma Serif/g; s/IBMPlexSerif/FirmaSerif/g' name.ttx > name-nowa.ttx
ttx -q -m plex.ttf -o firma-serif.ttf name-nowa.ttx
ttx -q -t name -o - firma-serif.ttf | grep -A1 'nameID="[146]" platformID="3"' | grep -v namerecord
# oczekiwane: Firma Serif
# oczekiwane: FirmaSerif-Regular
```

Zmień co najmniej nameID 1, 4, 6 i 16 (jeśli jest). Notę o prawach (nameID 0) i nameID 13
zostaw bez zmian.

### 4. Polskie znaki w cmap, także w WOFF2

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexSerif-Regular.ttf plex.ttf
pyftsubset plex.ttf --text="Zażółć" --flavor=woff2 --output-file=maly.woff2
for kod in 0x105 0x142 0x17c 0x20ac; do
  printf '%s:%s ' $kod "$(ttx -q -t cmap -o - maly.woff2 | grep -c "code=\"$kod\"" || true)"
done; echo
# oczekiwane: 0x105:0 0x142:2 0x17c:2 0x20ac:0
```

Liczba to wpisy w podtabelach `cmap` (zwykle dwie: format 4 i 12); `0` = znaku brak. WOFF2 nie trzeba
rozpakowywać — `ttx` czyta go wprost.

## Pułapki

- Pełny zrzut IBM Plex Serif to prawie 4 MB XML; kroje CJK i zmienne — dziesiątki MB. Zawsze `-l`,
  potem `-t`.
- Bez `-o` zrzut trafia do `kroj.ttx` obok kroju, a przy istniejącym pliku powstaje `kroj#1.ttx`
  (nie nadpisuje). Z jawnym `-o plik.ttx` plik jest nadpisywany.
- Bez `-q` przy `-o -` na wyjście trafia też „Dumping …” — w potokach dawaj `-q`.
- `-m` i `--flavor` się wykluczają; WOFF2 z poprawionego kroju zrób w drugim kroku
  (`pyftsubset … --flavor=woff2` albo `fonttools ttLib.woff2 compress`).
- Błąd opcji wypisuje całą pomoc, a komunikat jest w ostatnim wierszu (`ERROR: …`).
- `sed` na całej tabeli `name` zmienia też notę o prawach autorskich i opis — ogranicz zmiany do
  potrzebnych nameID i przejrzyj wynik.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ttx` · danaco-id-0620 · plik `SKILL.md`
