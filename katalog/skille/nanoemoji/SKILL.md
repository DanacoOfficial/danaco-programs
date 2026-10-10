---
name: nanoemoji
description: "Buduje kolorowy krój z plików SVG (nanoemoji 0.16.0, Google): emoji i ikony marki w kolorze jako znaki fontu w formatach COLRv0, COLRv1 (gradienty), OT-SVG i CBDT (bitmapy); nazwa pliku emoji_uXXXX.svg wyznacza znak Unicode, ikony marki trafiają do obszaru prywatnego U+E000. Używaj zawsze, gdy pada: emoji marki jako font, kolorowe ikony jako znaki, własne emoji do aplikacji, font kolorowy COLR, ikony wpisywane z klawiatury — także gdy użytkownik nie wymienia nanoemoji. Jednokolorowy font ikon na stronę: fantasticon; ikony SVG na stronę bez fontu: svg-sprite."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0584
  program: nanoemoji
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.16.0"
---

# nanoemoji — font kolorowy z SVG

`nanoemoji` upraszcza każdy SVG (`picosvg`: same ścieżki, bez grup, masek i tekstu) i składa z nich
krój, w którym glif ma kolory. Tak powstają własne emoji aplikacji albo ikony marki, które pisze się
jak litery, skalują się z tekstem i dziedziczą jego wysokość linii.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `nanoemoji` (środowisko `grafika/kroje-python`, wspólne z `diffenator2`, `pyftfeatfreeze`) |
| wejście | pliki SVG nazwane `emoji_uXXXX.svg` (sekwencje: `emoji_u1f469_200d_1f4bc.svg`) |
| wynik | **`build/<output_file>`** w bieżącym katalogu (mimo komunikatu „Wrote marka.ttf”), plus pliki pośrednie |
| czas | 4 glify: 8 s; 40 emoji Twemoji: ok. 3 s na format (pomiar 02.10.2026) |

Uruchamiaj w osobnym katalogu roboczym — program zostawia `build/` i `build.ninja`.

## Formaty

| `--color_format` | Rozmiar (40 Twemoji) | Podgląd `hb-view` | Gdzie działa |
|---|---|---|---|
| `glyf_colr_0` (COLRv0) | 15 364 B | tak | wszystkie współczesne przeglądarki, Windows, macOS; **bez gradientów** |
| `glyf_colr_1` (COLRv1) | 15 060 B | tak | Chrome, Edge, Firefox, Android; **nie Safari** |
| `picosvg` (OT-SVG) | 56 744 B | pusty (cairo nie rysuje OT-SVG) | Firefox, Safari, Adobe; nie Chrome |
| `cbdt` (bitmapy) | 55 560 B | tak | Android, Chrome; rastrowe przy powiększeniu |

Decyzja: ikony płaskie na stronę i do aplikacji — COLRv0; z gradientem — COLRv1 plus zapas (COLRv0
albo SVG w `<img>`) dla Safari; do druku i programów Adobe — nie font, tylko SVG/PDF ikon.

## Przygotowanie SVG

- Jeden glif = jeden plik, kwadratowy `viewBox` (np. `0 0 36 36`).
- Bez `<text>` (zamień napis na krzywe w `inkscape` albo `fonttools`), bez filtrów, masek i rastrów.
- Kolory jako pełne `fill`; dla ikon marki użyj obszaru prywatnego `emoji_ue000.svg`…`emoji_ue0ff.svg`,
  żeby nie nadpisać prawdziwych emoji.
- Przed budową uprość SVG: `svgo` albo `oslllo-svg-fixer` (obrysy na wypełnienia).

## Przepisy

### 1. Ikona marki i emoji w jednym kroju COLRv0

```bash przepis
# opcja-spoza-pomocy: --family — nanoemoji --helpfull
# opcja-spoza-pomocy: --output_file — nanoemoji --helpfull
# opcja-spoza-pomocy: --color_format — nanoemoji --helpfull
mkdir -p svg
T=/danaco-nexus/danaco-programs/zasoby/grafika/ilustracje/twemoji/assets/svg
for k in 1f600 1f680; do cp "$T/$k.svg" "svg/emoji_u$k.svg"; done
cat > svg/emoji_ue000.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36"><circle cx="18" cy="18" r="16" fill="#1D4ED8"/><path d="M10 16h16v4H10z" fill="#F59E0B"/></svg>
EOF
nanoemoji --family "Marka Ikony" --output_file marka.ttf --color_format glyf_colr_0 svg/emoji_u*.svg > log.txt 2>&1
fonttools ttx -q -l build/marka.ttf | grep -oE 'COLR|CPAL' | tr '\n' ' '; echo
hb-shape --no-positions build/marka.ttf -u U+E000,U+1F600,U+0041
# oczekiwane: COLR CPAL
# oczekiwane: [gid
# oczekiwane: |gid0=2]
```

Znak spoza zestawu (tu „A”) daje glif 0, czyli `.notdef` (font nie ma nazw glifów) — font kolorowy zawiera tylko zdefiniowane glify, więc
w CSS stawiaj go przed zwykłym krojem: `font-family: "Marka Ikony", "Inter", sans-serif`.

### 2. Podgląd i kontrola liczby kolorów

```bash przepis
# opcja-spoza-pomocy: --family — nanoemoji --helpfull
# opcja-spoza-pomocy: --output_file — nanoemoji --helpfull
# opcja-spoza-pomocy: --color_format — nanoemoji --helpfull
mkdir -p svg
cat > svg/emoji_ue000.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36"><circle cx="18" cy="18" r="16" fill="#1D4ED8"/><path d="M10 16h16v4H10z" fill="#F59E0B"/></svg>
EOF
nanoemoji --family "Marka Ikony" --output_file marka.ttf --color_format glyf_colr_0 svg/emoji_ue000.svg > log.txt 2>&1
hb-view --font-size=96 -u U+E000 -o podglad.png build/marka.ttf
magick podglad.png -format '%[hex:p{60,64}]\n' info:
# oczekiwane: 1D4ED8
```

Obejrzyj podgląd (Read na PNG) przed oddaniem; OT-SVG w `hb-view` zawsze wyjdzie pusty — to ograniczenie
podglądu, nie fontu.

### 3. Tekst w SVG przerywa budowę

```bash przepis
# opcja-spoza-pomocy: --family — nanoemoji --helpfull
# opcja-spoza-pomocy: --output_file — nanoemoji --helpfull
# opcja-spoza-pomocy: --color_format — nanoemoji --helpfull
mkdir -p svg
cat > svg/emoji_ue001.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36"><text x="4" y="28" font-size="24">A</text></svg>
EOF
nanoemoji --family X --output_file x.ttf svg/emoji_ue001.svg > log.txt 2>&1 || echo "kod=$?"
grep -o 'BadElement: [^ ]*' log.txt | head -1
# oczekiwane: kod=1
# oczekiwane: BadElement: /svg[0]/text[0]
```

## Pułapki

- Wynik jest w `build/`, nie obok SVG — skrypt, który szuka `marka.ttf` w bieżącym katalogu, nie znajdzie go.
- Gradienty w COLRv0 są spłaszczane — sprawdź podgląd albo użyj COLRv1.
- Obrysy (`stroke`) picosvg zamienia na wypełnienia; bardzo cienkie linie mogą zniknąć w małym stopniu.
- W Wordzie i PowerPoincie fonty COLR działają różnie zależnie od wersji — ikony do dokumentów biurowych
  dawaj jako SVG/PNG.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nanoemoji` · danaco-id-0584 · plik `SKILL.md`
