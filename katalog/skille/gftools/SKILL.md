---
name: gftools
description: "Zestaw narzędzi Google Fonts do produkcji krojów (gftools 0.10.0, ponad 80 podpoleceń): builder buduje rodzinę TTF i OTF ze źródeł UFO, designspace lub glyphs według pliku config.yaml (fontmake i ninja), fix-font i fix-family poprawiają metadane i tabele według zasad Google Fonts, gen-static wycina instancję statyczną z kroju zmiennego, rename-font zmienia nazwę rodziny, has-glyph szuka znaku w katalogu krojów, gen-stat buduje tabelę STAT. Używaj zawsze, gdy trzeba zbudować krój marki ze źródeł, przygotować krój do wydania, zrobić statyczną grubość z kroju zmiennego, zmienić nazwę kroju dla klienta albo sprawdzić, który krój ma dany znak, także gdy użytkownik nie wymienia programu. Szybka kompilacja jednego źródła to fontc, kontrola jakości fontspector, edycja glifów fontparts."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci (poza podpoleceniami Google Fonts API); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0563
  program: gftools
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# gftools — budowa i poprawki krojów według Google Fonts

`gftools <podpolecenie>`; lista: `gftools --list-subcommands`, pomoc: `gftools <podpolecenie> --help`.
Program jest w środowisku Pythona z fontmake, ninja i fontTools.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gftools` → nakładka `/danaco-nexus/danaco-programs/bin/gftools` (dokłada do `PATH` katalog `grafika/gftools/srodowisko/bin` z `fontmake`, `ninja`, `gftools-fix-font`) |
| wersja | 0.10.0 (`--version` drukuje też logo) |
| czas | `fix-font` i `gen-static` około 2 s; `builder` dla małego UFO około 20–30 s |
| kroje do prób | `/danaco-nexus/danaco-programs/zasoby/kroje` (np. `Figtree[wght].ttf`) |

Kiedy co innego: kompilacja jednego źródła bez rodziny — `fontc` (szybsze); kontrola jakości —
`fontspector`; porównanie wersji — `diffenator2`; edycja glifów i kerningu — `fontparts`; podzbiór
do WWW — `pyftsubset`, `glyphhanger`; hinting — `ttfautohint`.

## Najczęstsze podpolecenia

| Podpolecenie | Działanie |
|---|---|
| `builder config.yaml` | rodzina ze źródeł: TTF, OTF, krój zmienny, WOFF2, `fix-font` na końcu |
| `fix-font kroj.ttf -o wy.ttf` | poprawki: teksty tabeli `name`, `gasp`/`prep` dla krojów bez hintingu, instancje `fvar`, nameID 25 |
| `fix-family *.ttf` | to samo dla całej rodziny, z kontrolą spójności |
| `gen-static zmienny.ttf "Rodzina" "Styl" --coordinates wght=600 -o wy.ttf` | instancja statyczna |
| `rename-font kroj.ttf "Nowa Nazwa" -o wy.ttf` | nowa nazwa rodziny we wszystkich wpisach `name` |
| `has-glyph katalog 'ą'` | pliki TTF w katalogu zawierające znak (bez trafienia: brak wyjścia, kod 0) |
| `gen-stat`, `fix-vertical-metrics`, `fix-fstype`, `update-version`, `varfont-info` | tabela STAT, metryki pionowe, fsType, wersja, osie kroju zmiennego |

## Przepisy

### 1. Statyczna grubość z kroju zmiennego

Grubość 600 ma w tabeli `name` rodzinę „Figtree Marka SemiBold” i styl „Regular” — tak działa
łączenie stylów RIBBI dla grubości spoza Regular i Bold.

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" "Figtree[wght].ttf"
gftools gen-static "Figtree[wght].ttf" "Figtree Marka" "SemiBold" --coordinates wght=600 -o Marka-SemiBold.ttf > log.txt 2>&1
fontparts -c "
from fontTools.ttLib import TTFont
f = TTFont('Marka-SemiBold.ttf')
print('zmienny:', 'fvar' in f, 'waga:', f['OS/2'].usWeightClass, 'pełna nazwa:', f['name'].getDebugName(4))"
# oczekiwane: zmienny: False waga: 600 pełna nazwa: Figtree Marka SemiBold
```

### 2. Nowa nazwa kroju i wyszukanie znaku

```bash przepis
mkdir -p kroje
cp "/danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexMono-Regular.ttf" kroje/
gftools rename-font kroje/IBMPlexMono-Regular.ttf "Klient Mono" -o kroje/klient.ttf > log.txt 2>&1
fontparts -c "from fontTools.ttLib import TTFont; n = TTFont('kroje/klient.ttf')['name']; print(n.getDebugName(1), '|', n.getDebugName(6))"
gftools has-glyph kroje 'ą' | sort
echo "chiński znak: $(gftools has-glyph kroje '你' | wc -l) plików"
# oczekiwane: Klient Mono | KlientMono-Regular
# oczekiwane: [FOUND] 'ą' (U+0105) in kroje/IBMPlexMono-Regular.ttf
# oczekiwane: chiński znak: 0 plików
```

### 3. Poprawki metadanych przed wydaniem

`fix-font` nie zmienia projektu glifów ani kerningu; na kroju już poprawnym aktualizuje tylko teksty
tabeli `name`. Zawsze zapisuj do nowego pliku (`-o`).

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" "Figtree[wght].ttf"
gftools fix-font "Figtree[wght].ttf" -o Figtree-fix.ttf > log.txt 2>&1
grep -o 'Updated license strings' log.txt
fontparts -c "from fontTools.ttLib import TTFont; f = TTFont('Figtree-fix.ttf'); print('gasp:', 'gasp' in f, 'nameID13:', f['name'].getDebugName(13)[:44])"
# oczekiwane: Updated license strings
# oczekiwane: gasp: True nameID13: This Font Software is licensed under the SIL
```

### 4. Rodzina ze źródła UFO przez builder

`outputDir` podawaj zawsze — domyślnie wyniki trafiają do `../fonts` względem `config.yaml` (układ
repozytoriów Google Fonts: `sources/` i `fonts/`). Builder zostawia `build.ninja` i pliki pośrednie
w katalogu roboczym.

```bash przepis
# limit: 420
fontparts -c "
import fontParts.world as fp
f = fp.NewFont(familyName='Proba Marka', styleName='Regular')
f.info.unitsPerEm = 1000; f.info.ascender = 750; f.info.descender = -250; f.info.capHeight = 700; f.info.xHeight = 500
for nazwa, kod, szer in [('space', 0x20, 250), ('nbspace', 0xA0, 250), ('A', 0x41, 600)]:
    g = f.newGlyph(nazwa); g.unicodes = [kod]; g.width = szer
p = f['A'].getPen(); p.moveTo((50, 0)); p.lineTo((300, 700)); p.lineTo((550, 0)); p.closePath()
f.save('Proba-Regular.ufo')"
printf 'sources:\n  - Proba-Regular.ufo\nfamilyName: Proba Marka\noutputDir: wynik\nbuildVariable: false\nbuildWebfont: false\nautohintTTF: false\n' > config.yaml
nice -n 10 timeout 400 gftools builder config.yaml > log.txt 2>&1
find wynik -type f | sort
# oczekiwane: wynik/otf/Proba-Regular.otf
# oczekiwane: wynik/ttf/Proba-Regular.ttf
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FileNotFoundError: 'fontmake'` w builder | `PATH` bez środowiska programu (nakładka sprzed 10.10.2026) | `PATH=/danaco-nexus/danaco-programs/grafika/gftools/srodowisko/bin:$PATH` |
| kroje pojawiły się katalog wyżej | domyślne `outputDir: ../fonts` | `outputDir` w `config.yaml` |
| `build.ninja` i pliki pośrednie w projekcie | praca builder | uruchamiaj w osobnym katalogu |
| teksty tabeli `name` zmienione | `fix-font` wpisuje standardowe teksty Google Fonts | porównaj tabelę `name` przed i po (`ttx -t name`) |
| styl „Regular” przy grubości 600 | łączenie RIBBI | to poprawne; pełna nazwa w nameID 4, typograficzna w 16/17 |
| `has-glyph` milczy | brak trafień (kod 0) | licz wiersze wyniku |
| `--version` drukuje logo | baner programu | wersję czytaj z ostatniego wiersza |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gftools` · danaco-id-0563 · plik `SKILL.md`
