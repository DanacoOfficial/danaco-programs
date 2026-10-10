---
name: birdfont-export
description: "birdfont-export (Birdfont 2.33.6) składa prosty font TTF, EOT i SVG z liter narysowanych w plikach SVG: birdfont-import zbiera pliki A.svg lub U+0105.svg w projekt .bf, birdfont-export zapisuje font. Paczka daje skrypt litery-do-fontu.sh, który waliduje nazwy plików, buduje font, ustawia własną nazwę rodziny zamiast Typeface i sprawdza cmap, oraz trzy wzorcowe glify. Używaj, gdy z kilku narysowanych liter, logotypu lub ikon marki trzeba szybko zrobić font do wpisywania w programach biurowych. Krój tekstowy z kerningiem i wariantami budują fontc i fontforge, kolorowe ikony jako font robi nanoemoji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0540
  program: birdfont-export
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.33.6"
---

# birdfont-export

Birdfont składa font z konturów w plikach SVG: `birdfont-import` tworzy projekt `.bf`, `birdfont-export` zapisuje TTF, EOT albo font SVG. To narzędzie do logotypu lub kilku ikon jako znaków fontu, nie do kroju tekstowego (brak kerningu
i metryk projektowych). Pracuje offline na CPU w ułamkach sekundy.

## Kiedy birdfont-export, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| font z 3–10 narysowanych liter lub ikon (jednobarwny) | `birdfont-export` |
| kolorowe emoji i ikony marki jako font | `nanoemoji` |
| krój tekstowy z kerningiem, wariantami, metrykami | `fontc` (ze źródeł UFO), `fontforge` |
| ikony z SVG jako font ikon dla stron | `fantasticon` |
| edycja istniejącego fontu | `fontforge`, `fonttools` |
| kontrola jakości | `fontspector` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `birdfont-import PROJEKT.bf SVG…` i `birdfont-export -t -o KATALOG PROJEKT.bf` (Birdfont 2.33.6, pakiet systemowy) |
| nazwy plików | `A.svg` (znak) albo `U+0105.svg` (kod); inne nazwy przerywają import (kod 255) |
| wynik `-t` | `Typeface.ttf`, `Typeface Mac.ttf`, `Typeface.eot`; rodzina zawsze „Typeface” |
| `-s` | font SVG (`Typeface.svg`) |
| ostrzeżenia | Vala i GTK na stderr (`glyph has already been added: .notdef`) nieszkodliwe |
| katalog wyjściowy | musi istnieć; kolejny eksport nadpisuje pliki |

## Przepisy

### Font z glifów SVG ze zmianą nazwy rodziny

```bash przepis
$SKILL_DIR/scripts/litery-do-fontu.sh $SKILL_DIR/assets "Znaki Marki" znaki.ttf
/danaco-nexus/danaco-programs/kod/narzedzia/fonttools/srodowisko/bin/python3 -c "
from fontTools.ttLib import TTFont
f = TTFont('znaki.ttf'); c = f.getBestCmap()
print([chr(k) for k in (0x41, 0x42, 0x105) if k in c])
print(f['name'].getDebugName(1))"
# oczekiwane: OK znaki.ttf: rodzina Znaki Marki
# oczekiwane: ['A', 'B', 'ą']
# oczekiwane: Znaki Marki
```

Skrypt waliduje nazwy plików, importuje wszystkie SVG z katalogu, eksportuje TTF, ustawia nazwę rodziny (name ID 1, 4, 6) i sprawdza, że każdy glif jest w cmap. Kod 1 oznacza brak glifu w cmap.

### Ręczny import i eksport oraz pliki wynikowe

```bash przepis
A=$SKILL_DIR/assets
birdfont-import projekt.bf $A/A.svg $A/B.svg $A/U+0105.svg > /dev/null 2>&1
mkdir out
birdfont-export -t -o out projekt.bf > /dev/null 2>&1
ls out
# oczekiwane: Typeface.ttf
# oczekiwane: Typeface Mac.ttf
# oczekiwane: Typeface.eot
```

Rodzina w pliku to „Typeface”: zmień nazwę od razu (np. `mv out/Typeface.ttf znaki.ttf`) i ustaw nazwę fontTools, bo kolejny eksport do `out` nadpisze pliki.

### Font SVG zamiast TTF

```bash przepis
A=$SKILL_DIR/assets
birdfont-import projekt.bf $A/A.svg $A/B.svg > /dev/null 2>&1
mkdir out
birdfont-export -s -o out projekt.bf > /dev/null 2>&1
ls out
grep -c "<glyph " out/Typeface.svg
# oczekiwane: Typeface.svg
```

### Zła nazwa pliku SVG

```bash przepis
cp $SKILL_DIR/assets/A.svg logo.svg
birdfont-import zly.bf logo.svg > blad.txt 2>&1 || echo "kod=$?"
grep -o "logo.svg is not the name of a glyph or a Unicode value." blad.txt
$SKILL_DIR/scripts/litery-do-fontu.sh . "Logo" logo.ttf 2>&1 | grep -o "nazwa logo.svg musi być znakiem" || true
# oczekiwane: kod=255
# oczekiwane: logo.svg is not the name of a glyph or a Unicode value.
# oczekiwane: nazwa logo.svg musi być znakiem
```

Import kończy się kodem 255 i komunikatem o nazwie glifu; skrypt paczki odrzuca złe nazwy przed importem, z kodem 2.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `is not the name of a glyph or a Unicode value.` | nazwa pliku nie jest znakiem ani kodem | `A.svg` albo `U+0105.svg` |
| rodzina „Typeface” w programie biurowym | domyślna nazwa eksportu | `scripts/litery-do-fontu.sh` albo fontTools (name ID 1, 4, 6) |
| pliki znikły po drugim eksporcie | stałe nazwy `Typeface.*` w tym samym katalogu | osobny katalog albo zmiana nazwy |
| `--filter` nie zawęził glifów | zachowanie opcji w tej wersji | wybierz pliki SVG przed importem |
| ostrzeżenia Vala i GTK | zachowanie programu | pomiń; kod 0 i pliki w katalogu rozstrzygają |
| font nie nadaje się do akapitu | brak kerningu i metryk projektowych | `fontc`, `fontforge` |

Nazwy, rysunek glifu, opcje i granice zastosowania: `references/przygotowanie-glifow-svg.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/litery-do-fontu.sh` | font z katalogu SVG z walidacją nazw, nazwą rodziny i sprawdzeniem cmap |
| `assets/A.svg` | wzorcowy glif: kwadrat w `viewBox 0 0 100 100` |
| `assets/B.svg` | wzorcowy glif: koło |
| `assets/U+0105.svg` | wzorcowy glif nazwany kodem Unicode (trójkąt dla „ą”) |
| `references/przygotowanie-glifow-svg.md` | nazwy plików, rysunek glifu, polecenia i opcje, wynik i nazwa rodziny, granice zastosowania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `birdfont-export` · danaco-id-0540 · plik `SKILL.md`
