---
name: fontspector
description: "Sprawdza pliki krojów TTF i OTF (fontspector 1.8.0, następca fontbakery) zestawami kontroli: profil universal (125 kontroli), opentype i googlefonts (203 kontrole), z raportem HTML, JSON, CSV albo Markdown, wyborem i wykluczaniem kontroli, progiem kodu wyjścia i automatyczną poprawką części błędów (--hotfix). Używaj zawsze, gdy trzeba ocenić krój marki lub krój z internetu przed publikacją, sprawdzić krój po kompilacji fontc albo poprawkach gftools, wpiąć kontrolę kroju w CI albo ustalić, które FAIL mają realny skutek, także gdy użytkownik nie wymienia programu. Porównanie dwóch wersji kroju robi diffenator2, poprawki metadanych gftools fix-font, podgląd kształtowania hb-shape i hb-view, edycję fontparts."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; profil googlefonts sięga do sieci, bez niej --skip-network; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0561
  program: fontspector
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.8.0"
---

# fontspector — kontrola jakości krojów

Każda kontrola zwraca PASS, INFO, WARN, FAIL, FATAL, SKIP albo ERROR, a podsumowanie `Summary:` zbiera
liczby. Kod wyjścia 1 pojawia się, gdy choć jedna kontrola osiągnie próg `-e` (domyślnie FAIL).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fontspector` → nakładka `/danaco-nexus/danaco-programs/bin/fontspector` (ustawia `HOME` na katalog konta w `/danaco-nexus/danaco-cache/konta`, bo raport HTML zapisuje tam szablony) |
| wersja | 1.8.0 (Rust) |
| czas | profil universal na kroju zmiennym około 1 s |
| kroje do prób | `/danaco-nexus/danaco-programs/zasoby/kroje` (np. `Figtree[wght].ttf`) |

Kiedy co innego: porównanie dwóch wersji — `diffenator2`; poprawki metadanych i tabel —
`gftools fix-font`; kształtowanie i wygląd tekstu — `hb-shape`, `hb-view`; edycja glifów i kerningu —
`fontparts`; kompilacja źródeł — `fontc`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-p universal\|opentype\|googlefonts` | profil (domyślnie `universal`) |
| `-c id`, `-x id` | tylko te kontrole / bez tych (fragment nazwy wystarcza) |
| `-L` | lista kontroli profilu |
| `-e warn\|fail\|fatal` | próg kodu wyjścia 1 |
| `-J 4` | liczba procesów (domyślnie wszystkie rdzenie — na wspólnym serwerze ogranicz) |
| `--html`, `--json`, `--csv`, `--ghmarkdown plik` | raport do pliku |
| `-q`, `--succinct`, `-l info` | mniej albo więcej komunikatów na terminalu |
| `--skip-network`, `--timeout s` | bez kontroli sieciowych (profil googlefonts) |
| `--hotfix` | poprawia część błędów **w pliku wejściowym** — pracuj na kopii |
| `--configuration plik.toml` | konfiguracja kontroli |

Wyjście terminala ma kody ANSI — do `grep` przepuść przez `sed 's/\x1b\[[0-9;]*m//g'` albo czytaj raport JSON.

## Przepisy

### 1. Profil universal na poprawnym kroju

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" Figtree.ttf
fontspector -J 4 -p universal Figtree.ttf > wynik.txt 2>&1
sed 's/\x1b\[[0-9;]*m//g' wynik.txt | grep -o 'FAIL: 0 FATAL: 0'
# oczekiwane: FAIL: 0 FATAL: 0
```

### 2. Brak twardej spacji: FAIL, kod 1 i poprawka --hotfix na kopii

Kopia Figtree bez znaku U+00A0 nie przechodzi kontroli `whitespace_glyphs`. `--hotfix` zmienia plik
w miejscu, więc zawsze pracuj na kopii.

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" Figtree.ttf
fontparts -c "
from fontTools.ttLib import TTFont
f = TTFont('Figtree.ttf')
for t in f['cmap'].tables: t.cmap.pop(0xA0, None)
f.save('bez-nbsp.ttf')"
kod=0; fontspector -J 4 -c whitespace_glyphs bez-nbsp.ttf > przed.txt 2>&1 || kod=$?
sed 's/\x1b\[[0-9;]*m//g' przed.txt | grep -o 'missing-whitespace-glyph-0x00A0'; echo "kod przed: $kod"
cp bez-nbsp.ttf poprawiony.ttf
fontspector -J 4 -c whitespace_glyphs poprawiony.ttf --hotfix -q || true
fontspector -J 4 -c whitespace_glyphs poprawiony.ttf -q && echo "po --hotfix: kod 0"
# oczekiwane: missing-whitespace-glyph-0x00A0
# oczekiwane: kod przed: 1
# oczekiwane: po --hotfix: kod 0
```

### 3. Profil googlefonts bez sieci i raport HTML

Profil googlefonts jest surowszy: na tym samym kroju zgłasza FAIL `canonical_filename`, bo nazwa pliku
nie odpowiada konwencji Google Fonts (`Figtree[wght].ttf`). Ma sens tylko przy publikacji w Google Fonts.

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" Figtree.ttf
fontspector -J 4 -p googlefonts --skip-network Figtree.ttf --html raport.html > gf.txt 2>&1 || true
sed 's/\x1b\[[0-9;]*m//g' gf.txt | grep -o 'bad-filename' | sed -n 1p
grep -c '<html' raport.html
# oczekiwane: bad-filename
# oczekiwane: 1
```

### 4. Raport JSON do skryptu i CI

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" Figtree.ttf
fontspector -J 4 -p universal Figtree.ttf --json raport.json -q
python3 -c "import json; d = json.load(open('raport.json')); print('FAIL:', d['summary'].get('FAIL', 0)); print('WARN > 0:', d['summary'].get('WARN', 0) > 0)"
# oczekiwane: FAIL: 0
# oczekiwane: WARN > 0: True
```

W raporcie JSON wyniki są w `results[plik][profil]` z polami `check_id`, `check_name` i statusami.

## Który FAIL ma skutek

Każdy FAIL sprawdź poleceniem pokazującym skutek, zanim uznasz krój za wadliwy (pomiary z 02.10.2026,
Satoshi z Fontshare: 19 FAIL w profilu universal):

| Kontrola | Jak sprawdzić skutek | Waga |
|---|---|---|
| `tabular_kerning` | `hb-shape --features=tnum kroj.otf "78"` — szerokości cyfr różne, kolumny tabel się rozjeżdżają | wysoka dla tabel i raportów |
| `whitespace_glyphs` (U+00A0) | `hb-shape kroj.otf $'a b'` — HarfBuzz podstawia spację, starsze programy pokazują prostokąt | średnia |
| `win_ascent_and_descent` | najwyższy glif powyżej `winAscent` przycinany w Windows; sprawdź, czy dotyczy polskich wersalików | zależnie od glifu |
| `legacy_accents` | samodzielne akcenty o zerowej szerokości nachodzą na sąsiada | niska |
| `no_mac_entries` | stare wpisy tabeli `name` | kosmetyczna |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1 mimo drobnych uwag | jakikolwiek FAIL | czytaj `Summary:` albo JSON; `-e fatal` w CI |
| plik wejściowy zmieniony | `--hotfix` działa w miejscu | najpierw kopia |
| zawieszenie lub błędy sieci w googlefonts | kontrole pobierają metadane Google Fonts | `--skip-network` |
| `panicked … Broken pipe` | wynik przez `head` | zapis do pliku, potem `head` |
| kody `\x1b[` w grep | kolory ANSI | `sed 's/\x1b\[[0-9;]*m//g'` |
| obciążenie wszystkich rdzeni | domyślne `-J` | `-J 4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontspector` · danaco-id-0561 · plik `SKILL.md`
