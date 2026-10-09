---
name: fontc
description: "fontc — kompilator krojów pisma napisany w Ruście (projekt Google Fonts): zamienia źródła UFO, designspace (wiele wzorców, osie wagi/szerokości) i pliki .glyphs na gotowy plik TTF, także zmienny, w ułamku sekundy (Oswald, 883 glify, font zmienny: 0,11 s). Sięgaj po ten skill przy poleceniach „skompiluj krój z UFO/designspace/.glyphs do TTF”, „zbuduj font zmienny z wzorców”, „szybka alternatywa dla fontmake”, „przygotuj krój z źródeł do publikacji/WWW” — razem z kontrolą fontspector, poprawkami gftools, instancjami statycznymi, hintingiem i WOFF2. Kompiluje WYŁĄCZNIE do TrueType (glyf) — nie edytuje glifów, nie generuje CFF, nie robi subsettingu (pyftsubset)."
license: fontc — licencja Apache License 2.0 lub MIT (projekt oferuje podwójne licencjonowanie, do wyboru przez użytkownika). Użycie komercyjne bez ograniczeń.
---

# fontc — kompilacja krojów ze źródeł do gotowych plików

## 1. Miejsce w procesie i kiedy sięgać

```
źródło (.glyphs / .designspace + UFO / .ufo)
  → fontc                     kompilacja do TTF (statyczny albo zmienny)
  → gftools fix-font          poprawki metadanych (gasp/prep, nazwy instancji, STAT…)
  → fontspector               kontrola jakości (FAIL = 0)
  → fonttools varLib.instancer / ttfautohint   (opcjonalnie) statyczne wagi, hinting
  → pyftsubset --flavor=woff2  podzbiór znaków i WOFF2 do WWW
  → hb-view / hb-shape        kontrola wzrokowa i kształtowania (polskie znaki, kerning)
```
- Edycja glifów: `fontforge`, `fontra` (skille `fontforge`, `narzedzia-krojow`).
- `fontmake` **nie jest zainstalowany** — fontc jest jedynym kompilatorem źródeł na serwerze.
- Prawdziwy CFF/OTF: fontc go nie zrobi (`-o x.otf` daje nadal `glyf`); jeśli klient wymaga CFF —
  `fontforge` (skrypt `generate("x.otf")`) albo zgłoś potrzebę `fontmake`.

Wersja: `fontc 1.0.0` (`fontc --vv`: rustc 1.98.1, release). Binarium Rust, offline, CPU.

## 2. Uruchamianie

```bash
fontc ZRODLO.glyphs|.designspace|.ufo -o wynik.ttf -b katalog_budowy
```
- **Logi (WARN/INFO) idą na stdout**, nie stderr — przekierowuj `> log.txt`, inaczej zaleją wyjście
  (Oswald: 370 linii ostrzeżeń).
- `-b` — katalog budowy (domyślnie `build/`, plik domyślny `build/font.ttf`); osobny `-b` dla każdego
  równoległego wariantu.
- Źródła z `/danaco-nexus/danaco-programs` (tylko do odczytu) najpierw skopiuj do katalogu zadania.
- Kody wyjścia: 0 sukces, 1 kontrolowany błąd (komunikat `ERROR fontc: …`), **101 = panika Rusta**
  (nieobsłużony przypadek w źródle — patrz sekcja 6).

## 3. Opcje istotne w praktyce (`fontc --help`)

| Opcja | Kiedy |
|---|---|
| `--flatten-components` | **zawsze do publikacji** — zagnieżdżone komponenty to FAIL w fontspector |
| `--decompose-transformed-components` | **zawsze do publikacji** — obrócone/odbite komponenty źle się hintują (FAIL) |
| `--skip-features` | szybki test samej geometrii (bez GSUB/GPOS) |
| `--no-production-names` | zostawia nazwy robocze glifów (debug); domyślnie nazwy produkcyjne |
| `--keep-direction` | nie odwracaj kierunku konturów (rzadko potrzebne) |
| `--emit-timing` | `trace.json` (Chrome trace) — gdzie ucieka czas przy dużych rodzinach |
| `--log debug` | pełny graf budowy — który etap padł |
| `-g REGEX` | **nie** ogranicza zestawu glifów w wyniku (sprawdzone: plik identyczny) — subsetting rób `pyftsubset` |

## 4. Przepis główny: od źródła .glyphs do fontu na stronę (sprawdzone 02.10.2026)

Źródło próbne: `Oswald.glyphs` (repozytorium googlefonts/OswaldFont, 1,2 MB, oś `wght` 200–700,
883 glify, łacina + cyrylica).

```bash
# 1. kompilacja zmiennego TTF
fontc Oswald.glyphs -o Oswald-VF.ttf -b bld --flatten-components --decompose-transformed-components > fontc.log
#    0,11 s, 56 MB RAM, 165 844 B; tablice: GDEF GPOS GSUB HVAR OS/2 STAT avar cmap fvar glyf gvar …

# 2. poprawki metadanych w stylu Google Fonts
gftools fix-font Oswald-VF.ttf -o Oswald-VF-fix.ttf
#    dodaje gasp+prep (font bez hintingu), nameID 25 (prefiks nazw PS instancji), instancje fvar

# 3. kontrola jakości
fontspector -J 8 Oswald-VF-fix.ttf > qa.txt; tail -1 qa.txt
```

Wynik kontroli `fontspector` (profil `universal`, 0,9 s):

| Etap | FAIL | WARN | Co zgłoszono |
|---|---|---|---|
| fontc bez flag | 8 | 6 | `missing-ps-name` ×6 (instancje fvar bez nazw PostScript), `found-nested-components`, `transformed-components` |
| fontc + `--flatten-components --decompose-transformed-components` | 6 | 6 | tylko `missing-ps-name` |
| + `gftools fix-font` | **0** | 6 | WARN: `fsselection_wws`, `contour_count`, `math_signs_width`, `unreachable_glyphs`, `suspicious_sidebearings` — do przeglądu, nie blokują |

```bash
# 4. kontrola kształtowania: kerning i polskie znaki
hb-shape Oswald-VF-fix.ttf "AVATAR"                 # 1+453|198+466… (z kerningiem)
hb-shape Oswald-VF-fix.ttf "AVATAR" --features=-kern # 1+492|198+505… (bez) → kerning działa
hb-shape Oswald-VF-fix.ttf "ąęłźżśćńóĄĘŁŹŻŚĆŃÓ"     # brak .notdef / gid0
hb-view Oswald-VF-fix.ttf "Zażółć gęślą jaźń" --variations=wght=200 --font-size=64 -O png -o lekki.png
hb-view Oswald-VF-fix.ttf "Zażółć gęślą jaźń" --variations=wght=700 --font-size=64 -O png -o gruby.png

# 5. WOFF2 z podzbiorem łacina + PL
U="U+0000-00FF,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2013-2014,U+2018-201E,U+20AC"
pyftsubset Oswald-VF-fix.ttf --unicodes="$U" --layout-features='*' --flavor=woff2 --output-file=Oswald-VF-pl.woff2
```

Rozmiary WOFF2 (zmierzone):

| Plik | Rozmiar |
|---|---|
| zmienny, pełny zestaw (883 glify) | 68 536 B |
| **zmienny, łacina + PL** | **26 016 B** — wszystkie wagi 200–700 |
| statyczny Bold (instancja), łacina + PL | 11 340 B |
| statyczny Bold + `ttfautohint`, łacina + PL | 17 844 B (+57%) |

Decyzja: strona używa ≥ 3 wag → jeden plik zmienny (26 KB < 3 × 11 KB); 1–2 wagi → instancje
statyczne. Hinting (`ttfautohint`) tylko gdy odbiorcy to Windows z małymi stopniami pisma; na
współczesnych ekranach HiDPI i macOS/Android bywa zbędny, a kosztuje ~+50% rozmiaru.

```bash
# instancja statyczna (bez --update-name-table: fontc nie zapisuje wartości osi w STAT,
# opcja kończy się „Cannot update name table since there are no STAT Axis Values”)
fonttools varLib.instancer Oswald-VF-fix.ttf wght=700 -o Oswald-Bold.ttf
ttfautohint Oswald-Bold.ttf Oswald-Bold-h.ttf
```
Nazwy w instancji zostają od fontu zmiennego — przed dystrybucją ustaw je (`gftools gen-static`
albo `fonttools ttLib` + edycja tablicy `name`), inaczej system pokaże „Oswald Regular” dla Bolda.

## 5. Kryteria jakości skompilowanego kroju

| Kryterium | Jak sprawdzić | Próg |
|---|---|---|
| kontrola zgodności | `fontspector -J 8 plik.ttf` | FAIL = 0; każdy WARN przejrzany |
| pokrycie znaków języka | `hb-shape` na zestawie znaków; `pyftsubset` nie doda brakujących | brak `.notdef` |
| kerning działa | `hb-shape` z i bez `--features=-kern` | różne przesunięcia dla par AV, To, Ty |
| interpolacja | `hb-view --variations=wght=MIN/MAX` + wartości pośrednie | brak wykręconych konturów, zapadnięć |
| metryki pionowe | `ttx -t OS/2 -t hhea` | `sTypoAscender`/`usWinAscent` obejmują akcenty (Ż, Ó); brak przycinania |
| osie | `ttx -t fvar` | zakres zgodny z projektem (Oswald: 200/400/700) |
| rozmiar | `ls -l` WOFF2 | strona: < 30–40 KB na plik kroju tekstu |

Ostrzeżenia fontc typu `Invalid kern side: @MMK_R_c, no group Side2("c")` (Oswald: ~370) oznaczają
klasy kerningu w źródle bez członków — dotyczą par, które i tak nie zadziałają; kerning reszty działa
(sprawdzone `hb-shape`). Zgłoś projektantowi, nie blokuje budowy.

## 6. Błędy i pułapki źródeł

- **Różne `features.fea` we wzorcach designspace** → `ERROR fontc: feature files are non-identical`
  (exit 1). Ujednolić pliki (`cp A.ufo/features.fea B.ufo/features.fea`) — wtedy prosty 2-wzorcowy
  designspace z osią `wght` buduje się poprawnie (8 644 B).
- **Panika `exit 101`** na `MutatorSans.designspace` (testowy zestaw fontra:
  `/danaco-nexus/danaco-programs/grafika/fontra/program/test-py/data/mutatorsans/`) — `ufo2fontir … toir.rs:189:
  called Option::unwrap() on a None value`, powtarzalna (sprawdzone ponownie 02.10.2026). Źródło łączy
  reguły podmian (`<rules>`), oś dyskretną `ital`, nieliniowe mapowanie osi i warstwy pomocnicze
  („sparse masters”). Postępowanie: zbuduj każdy UFO osobno (działa, ~4 ms), potem upraszczaj
  designspace (usuń warstwy pomocnicze, potem reguły), aż zbuduje się — znajdziesz konstrukcję, której
  fontc 1.0.0 nie obsługuje. Zgłoś to klientowi; bez `fontmake` nie ma obejścia na serwerze.
- **`unknown custom parameter`** (np. `Remove Glyphs`, `Write lastChange` w .glyphs) — fontc ignoruje
  parametry Glyphs, których nie zna; sprawdź, czy parametr wpływał na wynik (np. `Remove Glyphs` —
  usunięte glify trafią do fontu; usuń je potem `pyftsubset`).
- **`.otf` w nazwie nie zmienia formatu** — zawsze `glyf` (`ttx -l wynik.otf | grep -E "glyf|CFF"`).
- **Brak nazw PS instancji** (`missing-ps-name`) i brak `gasp/prep` — standardowo naprawia `gftools fix-font`.

## 7. Iteracyjna praca nad źródłem

Kompilacja trwa ułamek sekundy, więc pętla „zmiana źródła → kompilacja → `hb-view` próbki” może się
wykonywać przy każdej zmianie:
```bash
watchexec -w Oswald.glyphs -- 'fontc Oswald.glyphs -o podglad.ttf -b bld > /dev/null &&
  hb-view podglad.ttf "Hamburgefonstiv Zażółć" --variations=wght=700 -O png -o podglad.png'
```
(`watchexec` — skill o tej nazwie.) Próbka kontrolna: „Hamburgefonstiv” (proporcje i rytm),
pary kerningowe „AVATAR To Ty”, polskie znaki z ogonkami i kreską.

## 8. Łączenie z innymi programami

- Kontrola: `fontspector` (szybki następca fontbakery; `fontbakery` niezainstalowany), `gftools`
  (fix-font, gen-stat, gen-static) — skill `narzedzia-krojow`.
- Subsetting/WOFF2/kształtowanie: `pyftsubset`, `hb-shape`, `hb-view`, `hb-subset` — skille `hb-view`, `dane`.
- Edycja źródeł: `fontra`, `fontparts` (skill `narzedzia-krojow`), `fontforge`.
- Kroje ikon/emoji z SVG: `nanoemoji` (skill `narzedzia-krojow-pisma`).

## 9. Licencja

fontc: Apache-2.0 lub MIT. Plik wynikowy ma licencję **źródła** (np. Oswald — OFL-1.1: wolno
modyfikować i osadzać, ale zmieniony krój pod zastrzeżoną nazwą „Reserved Font Name” wymaga zmiany
nazwy — sprawdź `OFL.txt` źródła). Pobrane do testu źródło usuń po pracy.
