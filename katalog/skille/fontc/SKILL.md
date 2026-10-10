---
name: fontc
description: "Kompiluje źródła krojów pisma do TrueType (fontc 1.0.0, kompilator Google Fonts w Ruście): pojedyncze UFO, designspace z wieloma wzorcami i plik .glyphs do kroju statycznego albo zmiennego (fvar, gvar, STAT), z kerningiem i cechami OpenType, w ułamku sekundy (Oswald, 883 glify: 0,11 s). Używaj zawsze, gdy trzeba skompilować krój marki z UFO, designspace lub .glyphs od projektanta, zbudować krój zmienny z wzorców, szybko przebudowywać krój w pętli pracy nad źródłem albo sprawdzić, czy źródło się kompiluje, także gdy użytkownik nie wymienia programu. Kompiluje wyłącznie do glyf (bez CFF); poprawki metadanych robi gftools fix-font, pełną rodzinę z WOFF2 gftools builder, kontrolę fontspector, edycję fontparts."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0556
  program: fontc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.0.0"
---

# fontc — kompilacja krojów ze źródeł

`fontc ŹRÓDŁO -o wynik.ttf -b katalog_budowy`. Wejście to `.ufo`, `.designspace` albo `.glyphs`;
gotowy TTF lub OTF nie jest źródłem (`ERROR … Unrecognized source`, kod 1).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fontc` → `/danaco-nexus/danaco-programs/bin/fontc` (binarium Rust) |
| wersja | 1.0.0 |
| czas | małe źródło kilkadziesiąt ms, Oswald (883 glify, krój zmienny) 0,11 s |
| kody wyjścia | 0 sukces; 1 kontrolowany błąd (`ERROR fontc: …`); 101 panika Rusta na nieobsłużonej konstrukcji źródła |

Kiedy co innego: rodzina z poprawkami, krojami statycznymi i WOFF2 według `config.yaml` —
`gftools builder` (używa fontmake ze swojego środowiska, przyjmuje też `--experimental-fontc`);
poprawki metadanych — `gftools fix-font`; kontrola — `fontspector`; edycja źródeł — `fontparts`,
`fontforge`; podzbiór i WOFF2 — `pyftsubset`; prawdziwy CFF (OTF z krzywymi PostScript) — `fontforge`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-o plik.ttf` | wynik; bez tej opcji `build/font.ttf` w bieżącym katalogu |
| `-b katalog` | katalog budowy (osobny dla każdego równoległego wariantu) |
| `--flatten-components[=true]` | spłaszcza zagnieżdżone komponenty — do publikacji (inaczej FAIL w fontspector) |
| `--decompose-transformed-components` | komponenty obrócone lub odbite zamienia na kontury — do publikacji |
| `--decompose-components` | rozkłada wszystkie komponenty |
| `--skip-features` | sama geometria, bez GSUB i GPOS — szybki test |
| `--no-production-names`, `--keep-direction` | nazwy robocze glifów; bez odwracania konturów |
| `--emit-timing`, `--log debug` | ślad czasu, pełny dziennik etapów |

Dziennik (WARN, INFO) idzie na **stdout** — przekieruj go do pliku, bo duże źródło daje setki wierszy.
`-g REGEX` nie ogranicza zestawu glifów w wyniku; podzbiór rób `pyftsubset`.

## Przepisy

Źródła próbne tworzy `scripts/zrodla-probne.py` (interpreter `fontparts`): wzorce Light 300 i Bold 700
z glifami I, A, V, kerningiem A–V i plikiem `Proba.designspace` z osią `wght`.

### 1. Krój zmienny z designspace

```bash przepis
fontparts "$SKILL_DIR/scripts/zrodla-probne.py" zrodla
fontc zrodla/Proba.designspace -o Proba-VF.ttf -b budowa > fontc.log
fontparts -c "
from fontTools.ttLib import TTFont
t = TTFont('Proba-VF.ttf')
print('oś:', [(a.axisTag, a.minValue, a.maxValue) for a in t['fvar'].axes], 'glyf:', 'glyf' in t, 'GPOS:', 'GPOS' in t)"
# oczekiwane: źródła: Proba-Bold.ufo, Proba-Light.ufo, Proba.designspace
# oczekiwane: oś: [('wght', 300.0, 700.0)] glyf: True GPOS: True
```

### 2. Interpolacja i kerning w kształtowaniu

Szerokość glifu I rośnie między wzorcami 260 i 380 jednostek; kerning A–V −60 działa w każdej grubości.

```bash przepis
fontparts "$SKILL_DIR/scripts/zrodla-probne.py" zrodla > /dev/null
fontc zrodla/Proba.designspace -o Proba-VF.ttf -b budowa > fontc.log
hb-shape Proba-VF.ttf "I" --variations=wght=500
hb-shape Proba-VF.ttf "I" --variations=wght=700
hb-shape Proba-VF.ttf "AV"
# oczekiwane: [I=0+320]
# oczekiwane: [I=0+380]
# oczekiwane: [A=0+540|V=1+600]
```

### 3. Pojedynczy UFO, domyślne wyjście i rozszerzenie .otf

`-o x.otf` nie zmienia formatu — wynik nadal ma tabelę `glyf`, nie `CFF`.

```bash przepis
fontparts "$SKILL_DIR/scripts/zrodla-probne.py" zrodla > /dev/null
fontc zrodla/Proba-Light.ufo > /dev/null
ls build/font.ttf
fontc zrodla/Proba-Light.ufo -o Proba.otf -b budowa > /dev/null
fontparts -c "from fontTools.ttLib import TTFont; t = TTFont('Proba.otf'); print('glyf:', 'glyf' in t, 'CFF:', 'CFF ' in t)"
# oczekiwane: build/font.ttf
# oczekiwane: glyf: True CFF: False
```

### 4. Błędy: różne features.fea we wzorcach i gotowy TTF na wejściu

```bash przepis
fontparts "$SKILL_DIR/scripts/zrodla-probne.py" zle --rozne-fea > /dev/null
kod=0; fontc zle/Proba.designspace -o z.ttf -b b1 > zle.log 2>&1 || kod=$?
sed 's/\x1b\[[0-9;]*m//g' zle.log | grep -o 'feature files are non-identical' | sed -n 1p; echo "kod: $kod"
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" gotowy.ttf
kod=0; fontc gotowy.ttf -o x.ttf -b b2 > tt.log 2>&1 || kod=$?
sed 's/\x1b\[[0-9;]*m//g' tt.log | grep -o 'Unrecognized source' | sed -n 1p; echo "kod: $kod"
# oczekiwane: feature files are non-identical
# oczekiwane: kod: 1
# oczekiwane: Unrecognized source
```

## Po kompilacji

1. `gftools fix-font wynik.ttf -o wynik-fix.ttf` — nazwy PostScript instancji, `gasp`/`prep`.
2. `fontspector -J 4 wynik-fix.ttf` — FAIL = 0.
3. `hb-shape` i `hb-view` — kerning, polskie znaki, skrajne wartości osi.
4. `pyftsubset … --flavor=woff2` — krój na stronę.

Pełny proces z pomiarami na Oswald, kryteria jakości i znane błędy złożonych źródeł:
`references/publikacja-i-bledy-zrodel.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik `build/font.ttf` w projekcie | brak `-o` | zawsze `-o` i `-b` |
| setki wierszy WARN w terminalu | dziennik na stdout | `> fontc.log` |
| `feature files are non-identical`, kod 1 | różne `features.fea` we wzorcach | ujednolić pliki |
| `Unrecognized source`, kod 1 | TTF/OTF na wejściu | to nie źródło; zmiany w `fontTools`, `fontforge` |
| kod 101, `Option::unwrap()` | konstrukcja źródła nieobsługiwana w 1.0.0 | upraszczaj designspace albo `gftools builder` |
| FAIL nested/transformed components | komponenty w źródle | `--flatten-components --decompose-transformed-components` |
| klient chce CFF | fontc robi tylko `glyf` | `fontforge` albo `gftools builder` (fontmake) |

## Pliki paczki

- `scripts/zrodla-probne.py` — buduje małe źródła (dwa wzorce UFO i designspace) do prób kompilacji,
  interpolacji i błędu różnych `features.fea`; użyj, gdy sprawdzasz zachowanie fontc bez źródeł klienta.
- `references/publikacja-i-bledy-zrodel.md` — proces od `.glyphs` do WOFF2 z pomiarami, kryteria jakości,
  błędy złożonych źródeł; czytaj przy oddawaniu prawdziwej rodziny i przy panice kompilatora.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontc` · danaco-id-0556 · plik `SKILL.md`
