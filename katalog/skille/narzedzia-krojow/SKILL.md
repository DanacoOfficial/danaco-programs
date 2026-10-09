---
name: narzedzia-krojow
description: "Pięć narzędzi inżynierii krojów pisma pokrywających pełny cykl pracy z fontem programowo — fontparts (skryptowa edycja glifów UFO i kompilacja do OTF/TTF przez ufo2ft), fontra i fontra-workflow (edytor krojów w przeglądarce oraz wsadowe operacje na plikach .fontra/.designspace/.ufo z pliku YAML), fontspector (ponad 200 automatycznych kontroli jakości pliku kroju, następca fontbakery) i gftools (budowa rodziny krojów ze źródeł, poprawki tabel i metadanych wg standardu Google Fonts), plus skrypt kontroli pokrycia polskich znaków. Sięgaj po tę paczkę przy ocenie i przygotowaniu kroju marki: czy krój nadaje się do polskiego tekstu i do publikacji, które błędy kontroli mają realne skutki, czy licencja pozwala na zmiany, poprawki metadanych, podzbiór/scalenie glifów, kerning skryptem albo ręczna edycja glifu przez człowieka w przeglądarce."
---

# narzedzia-krojow — ocena, poprawki i edycja krojów pisma

## 1. Narzędzia i kolejność pracy

| Program | Wersja | Do czego |
|---|---|---|
| `fontspector` | 1.8.0 | kontrola jakości (profile `universal`, `opentype`, `googlefonts`), raport HTML |
| `gftools` | 0.10.0 | `fix-font`/`fix-family` (metadane, gasp/prep, nazwy instancji), `builder`, `gen-stat`, `gen-static` |
| `fontparts` | fontParts 1.1.1 + defcon + ufo2ft | skryptowa edycja UFO (glify, metryki, kerning), kompilacja |
| `fontra-workflow` | build 2026-09-24 | wsadowe operacje z YAML: podzbiór, skalowanie, scalanie, instancje |
| `fontra` | ten sam | edytor w przeglądarce dla człowieka (serwer HTTP) |
| `references/pokrycie_pl.py` | — | polskie znaki, typografia, metryki Windows, lista cech GSUB |

Kolejność przy kroju do marki:
```
1. LICENCJA          czy wolno modyfikować/konwertować/osadzać? (sekcja 2) — przed czymkolwiek
2. pokrycie_pl.py    polskie litery, „”, –, twarda spacja, metryki
3. fontspector       FAIL/WARN → ocena realnego skutku (sekcja 4)
4. poprawki          tylko gdy licencja pozwala: gftools fix-font, fontTools, fontparts
5. hb-shape/hb-view  kontrola kształtowania i wzrokowa (skill hb-view)
6. pyftsubset → WOFF2 (skill dane) — też tylko gdy licencja pozwala
```
Kompilacja ze źródeł .glyphs/.designspace: skill `fontc` (fontmake niezainstalowany). Edycja na pliku
binarnym bez UFO: `fontforge`. Podgląd: `hb-view`.

## 2. Licencja decyduje, co wolno zrobić (sprawdzone 02.10.2026)

Kroje na serwerze: `/danaco-nexus/danaco-programs/zasoby/kroje/` (74 pliki, spis `kroje.txt`, głównie OFL z
Google Fonts) oraz `zasoby/kroje/fontshare/` (licencja **FFL** Fontshare).

| Licencja | Modyfikacja, podzbiór, konwersja do WOFF2, `fix-font` | Osadzanie w PDF/stronie |
|---|---|---|
| OFL-1.1 (Google Fonts) | **tak**; zmieniony krój nie może nosić „Reserved Font Name” (sprawdź `OFL.txt`) | tak |
| Apache-2.0, MIT | tak | tak |
| **FFL (Fontshare: Satoshi, General Sans…)** | **NIE** — `FFL.txt`: zakaz modyfikacji, „subsetting, format conversion”, zmiany nazw i metadanych bez pisemnej zgody | tak, przy normalnym użyciu |
| komercyjne (licencja klienta) | zgodnie z umową — zwykle osobno desktop/web/app | zgodnie z umową |

Wniosek: dla Satoshi z Fontshare **nie wolno** robić `gftools fix-font`, `pyftsubset`, konwersji do
WOFF2 ani dodawać brakujących glifów — kontrola tak, poprawki nie. Do WWW pobierz oficjalne pliki
web z Fontshare albo wybierz krój OFL. Zawsze: `ls KATALOG_KROJU/*.txt` i przeczytaj licencję.

## 3. Pokrycie polskich znaków i metryki

```bash
PY=/danaco-nexus/danaco-programs/kod/narzedzia/fonttools/srodowisko/bin/python3
$PY /danaco-nexus/danaco-programs/katalog/skille/narzedzia-krojow/references/pokrycie_pl.py kroj.otf
```
Wynik dla Satoshi Regular (Fontshare):
```
  litery PL                    OK
  cudzysłowy PL i myślniki     OK
  twarda spacja, wielokropek   BRAK: U+00A0
  metryki: winAscent 1010 / yMax 1026 … (najwyższe glify mogą być przycinane w Windows)
  cechy GSUB: [… 'case', 'locl', 'ss01'…'ss04', 'tnum' …]
```
Figtree[wght] (OFL): wszystko OK, winAscent 979 ≥ yMax 912.

Uzupełnij wzrokowo — ogonki i kreski muszą być zaprojektowane, nie doklejone:
```bash
hb-view kroj.otf "Zażółć gęślą jaźń ĄĘŁŃÓŚŹŻ „cytat” – 1234" --font-size=72 -O png -o probka.png
```
Ogonek Ą/ę: przyklejony do prawej dolnej części litery, nie pod środkiem (to cedilla); kreska Ł
w połowie wysokości trzonu; kreska ź/ś/ń/ó pochylona, mocniejsza niż francuski akcent.

## 4. fontspector — które FAIL-e mają realny skutek

Pomiar 02.10.2026, profil `universal` (125 kontroli, 0,4–1,1 s):

| Krój | Wynik |
|---|---|
| Satoshi Regular (Fontshare) | PASS 61, WARN 8, **FAIL 19** |
| Figtree[wght] (OFL, Google Fonts) | PASS 94, WARN 4, FAIL 0 |
| Oswald zbudowany `fontc` + `gftools fix-font` (skill `fontc`) | PASS 92, WARN 6, FAIL 0 |

Rozbiór 19 FAIL-i Satoshi i sprawdzony skutek:

| Kontrola | Skutek w praktyce (sprawdzone) | Waga |
|---|---|---|
| `tabular_kerning` (kerning między `seven.tf` i `eight.tf`) | `hb-shape --features=tnum "78"` → 7 ma 630 zamiast 660 jedn.: **cyfry tabelaryczne nie trzymają kolumn** w tabelach finansowych | **wysoka** dla raportów/tabel → w CSS `font-kerning: none` w tabelach albo inny krój |
| `whitespace_glyphs` (brak U+00A0) | HarfBuzz/przeglądarki podstawiają glif `space` (sprawdzone `hb-shape`), więc twarde spacje z `typograf` działają; ryzyko w starszych programach (pusty prostokąt) | średnia |
| `family/win_ascent_and_descent` (1010 < 1026) | przycięty tylko `Aringacute` (Ǻ, yMax 1026); polskie wersaliki mieszczą się | niska dla PL |
| `legacy_accents` ×12 (akcenty spacjujące jako znaki łączące w GDEF) | `hb-shape "¨a"` → `dieresis` ma szerokość 0: samodzielny znak ¨ ` ´ nachodzi na sąsiada | niska (rzadkie w tekście) |
| `no_mac_entries` ×4 | brak — stare wpisy tablicy `name` dla Mac | kosmetyczna |

Zasada: **każdy FAIL sprawdź poleceniem pokazującym skutek** (`hb-shape`, `hb-view`, `pokrycie_pl.py`),
zanim uznasz krój za wadliwy albo zaczniesz poprawiać. Profil `googlefonts` (`-p googlefonts`) jest
surowszy i ma sens tylko przy publikacji w Google Fonts.

```bash
fontspector -J 8 -p universal kroj.otf --html raport.html > raport.txt; tail -1 raport.txt
fontspector -p universal -L | /usr/bin/grep -i kern          # lista kontroli
fontspector -p universal -c tabular_kerning kroj.otf          # jedna kontrola
```
Logi zawierają kody kolorów ANSI — do `grep` przepuść przez `sed 's/\x1b\[[0-9;]*m//g'`.

## 5. Poprawki (tylko gdy licencja pozwala)

**gftools fix-font** — standardowy zestaw poprawek metadanych:
```bash
gftools fix-font kroj.ttf -o kroj-fix.ttf
```
Robi (zależnie od kroju): dodaje `gasp`+`prep` dla krojów bez hintingu, nameID 25 i instancje `fvar`
w krojach zmiennych, aktualizuje teksty licencji. Na Oswaldzie z `fontc` usunęło 6 FAIL-i
(`missing-ps-name`); na Figtree (już poprawny) — tylko „Updated license strings”, wynik kontroli bez
zmian. Nie naprawia projektu glifów ani kerningu.

**Dodanie twardej spacji** (krój OFL bez U+00A0) — fontTools:
```python
from fontTools.ttLib import TTFont
f = TTFont("kroj.ttf")
for t in f["cmap"].tables:
    if t.isUnicode() and 0xA0 not in t.cmap: t.cmap[0xA0] = t.cmap[0x20]   # ten sam glif co spacja
f.save("kroj-nbsp.ttf")
```
Sprawdzone 02.10.2026: kopia Figtree bez U+00A0 → `fontspector -c whitespace_glyphs` FAIL; po
dopisaniu mapowania → PASS.

**Kerning i glify w UFO (fontparts)**:
```python
import fontParts.world as fp
f = fp.OpenFont("Kroj.ufo")
f.kerning[("A", "V")] = -60                    # para; grupy: f.groups["public.kern1.A"] = ["A","Agrave",…]
g = f.newGlyph("nbspace"); g.width = f["space"].width; g.unicodes = [0x00A0]
f.save("Kroj.ufo")
```
```python
import defcon
from ufo2ft import compileOTF
compileOTF(defcon.Font("Kroj.ufo")).save("Kroj.otf")     # 0,27 s dla małego UFO
```
Sprawdzone 02.10.2026: po kompilacji U+00A0 → `nbspace`, `hb-shape Kroj.otf "AV"` → `A=0+540`
(600 − 60: kerning trafił do GPOS).
Sprawdzone 01.10.2026: UFO od zera z jednym glifem (0,19 s), kompilacja do OTF (0,27 s, 820 B),
kerning zapisany w `kerning.plist`. Krój zbudowany tak „na szybko” ma w fontspector 6 FAIL-i
(m.in. błędne oznaczenie monospace w PANOSE/`post.isFixedPitch`, bo wszystkie glify mają tę samą
szerokość) — do produkcji źródła buduj porządnie i kompiluj `fontc`.

## 6. fontra-workflow — operacje wsadowe z YAML

Przykłady w instalacji: `/danaco-nexus/danaco-programs/grafika/fontra/program/test-py/data/workflow-sources/*.yaml`
(źródła `.fontra` w `test-py/data/workflow/`) — kopiuj do katalogu zadania.
```yaml
steps:
  - input: fontra-read
    source: Kroj.designspace          # .ufo, .designspace, .fontra, .ttf, .otf
  - filter: subset-glyphs
    glyphNamesFile: zostaw.txt        # jedna nazwa glifu w wierszu
  - output: fontra-write
    destination: Kroj-podzbior.fontra
```
```bash
fontra-workflow przeplyw.yaml --output-dir wynik/
```
Sprawdzone 01.10.2026: skalowanie (`filter: scale`, `scaleFactor: 0.75`) i podzbiór 2→1 glif po
~1,5 s. `--substitute KLUCZ:WARTOŚĆ` parametryzuje YAML. Do samego podzbioru gotowego pliku
OTF/TTF prostszy jest `pyftsubset` (skill `dane`); fontra-workflow ma sens na **źródłach**
(designspace/UFO) przed kompilacją.

## 7. fontra — edytor dla człowieka

```bash
fontra --http-port 12110 --host 127.0.0.1 filesystem katalog_z_krojem > fontra.log 2>&1 &
sleep 4; curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:12110/      # 200
ss -ltnp | /usr/bin/grep :12110          # PID procesu
kill <PID>                               # zatrzymanie po PID; nie używaj pkill -f
```
Sprawdzone 02.10.2026 (port z zakresu przydzielonego zadaniu). Agent nie edytuje w przeglądarce —
uruchamia serwer dla człowieka (adres + tunel SSH) albo robi te same zmiany skryptem (`fontparts`,
`fontra-workflow`). Nasłuch tylko na 127.0.0.1.

## 8. Kontrola końcowa

```bash
fontspector -J 8 -p universal wynik.ttf | tail -1        # FAIL 0 albo każdy FAIL opisany
$PY references/pokrycie_pl.py wynik.ttf                   # PL kompletne
hb-shape wynik.ttf "AVATAR To Ty"; hb-shape wynik.ttf "AVATAR" --features=-kern   # kerning działa
hb-shape wynik.ttf "1234567890" --features=tnum           # cyfry tabelaryczne równej szerokości
hb-view wynik.ttf "Zażółć gęślą jaźń" -O png -o probka.png
```

## 9. Licencje narzędzi

fontParts, defcon, ufo2ft: MIT; Fontra, fontspector, gftools: Apache-2.0. Licencja **kroju** jest
niezależna od narzędzia i decyduje o dozwolonych operacjach (sekcja 2).
