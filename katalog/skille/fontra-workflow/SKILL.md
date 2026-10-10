---
name: fontra-workflow
description: "fontra-workflow (Fontra, wersja rozwojowa z 24.09.2026) wykonuje wsadowe operacje na krojach pisma z pliku YAML: podzbiór glifów, instancja kroju zmiennego, skalowanie, scalanie dwóch krojów, osie, zaokrąglanie i upraszczanie konturów, metadane, cechy i kerning. Odczyt .ufo, .designspace, .fontra, .ttf i .otf, zapis tylko .fontra, .ufo i .designspace. Paczka daje szablony przepływów z podstawianiem wartości (--substitute) i skrypt podzbior-kroju.sh. Używaj, gdy trzeba zrobić podzbiór glifów kroju marki, wyciągnąć statyczną instancję z kroju zmiennego, scalić dwa kroje albo przeskalować kroj. Ręczną edycję glifów robi fontra, edycję skryptem fontparts, podzbiór pliku WOFF2 hb-subset."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0560
  program: fontra-workflow
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "fontra main 2026-09-24"
---

# fontra-workflow

Przepływ w YAML opisuje źródło, ciąg filtrów i miejsce zapisu: `input: fontra-read`, `filter: …`, `output: fontra-write`. Narzędzie operuje na źródłach kroju (`.fontra`, `.ufo`, `.designspace`) i na wczytanych
binarkach, a wynik zawsze jest źródłem; plik `.ttf` lub `.otf` zbuduj potem `fontc`. Szablony z `assets/` używają ciągów `"{KLUCZ}"` podstawianych opcją `--substitute`.

## Kiedy fontra-workflow, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| podzbiór, instancja, skalowanie, scalanie na źródłach | `fontra-workflow` |
| ręczna poprawka kształtu glifu przez człowieka | `fontra` |
| własna logika w Pythonie (kerning, metryki, glify) | `fontparts` |
| podzbiór gotowego fontu na stronę (WOFF2) | `hb-subset`, `glyphhanger` |
| edycja binarki, kontury, konwersje | `fontforge`, `fonttools` |
| kompilacja źródeł do OTF lub TTF | `fontc` |
| kontrola jakości kroju | `fontspector` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fontra-workflow konfiguracja.yaml --output-dir KAT [--substitute K:W]` → `/danaco-nexus/danaco-programs/bin/fontra-workflow` (Fontra z 24.09.2026) |
| odczyt | `.fontra`, `.ufo`, `.designspace`, `.ttf`, `.otf` |
| zapis | tylko `.fontra`, `.ufo`, `.designspace` |
| ścieżki w YAML | względne liczą się od katalogu pliku YAML; podawaj bezwzględne |
| `--output-dir` | musi istnieć; `destination` jest względny do niego |
| czas | podzbiór kroju zmiennego około 0,5 s |
| wzorce | `/danaco-nexus/danaco-programs/grafika/fontra/program/test-py/data/workflow-sources/*.yaml` (ponad 80 przykładów filtrów) |

## Przepisy

### Podzbiór glifów kroju do źródła .fontra

```bash przepis
F="/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf"
$SKILL_DIR/scripts/podzbior-kroju.sh "$F" mini.fontra A,B,space,Aogonek wynik
ls wynik/mini.fontra/glyphs
# oczekiwane: OK wynik/mini.fontra (5 glifów)
# oczekiwane: Aogonek^1.json
# oczekiwane: uni0328.json
```

Ą ciągnie glif składowy `uni0328` (ogonek), więc w wyniku jest pięć glifów, nie cztery. Nazwy glifów, nie znaki.

### Instancja z kroju zmiennego do statycznego UFO

```bash przepis
F="/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf"
mkdir wynik
fontra-workflow $SKILL_DIR/assets/instancja.yaml --output-dir wynik --substitute "ZRODLO:$F" --substitute "GLIFY:[A,B]" --substitute WAGA:500 --substitute CEL:instancja.ufo > /dev/null 2>&1
ls wynik/instancja.ufo
# oczekiwane: fontinfo.plist
# oczekiwane: glyphs
```

`instantiate` z `location: {wght: 500}` usuwa oś, dlatego zapis do pojedynczego UFO działa; bez niej kończy się `The single-UFO backend does not support variation axes`. Nazwa osi to `wght` (etykieta `Weight`
nie pasuje).

### Skalowanie

```bash przepis
F="/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf"
$SKILL_DIR/scripts/podzbior-kroju.sh "$F" a.fontra A wynik > /dev/null
fontra-workflow $SKILL_DIR/assets/skalowanie.yaml --output-dir wynik --substitute "ZRODLO:$PWD/wynik/a.fontra" --substitute WSPOLCZYNNIK:0.5 --substitute CEL:a-pol.fontra > /dev/null 2>&1
a=$(grep -o '"xAdvance": [0-9.]*' wynik/a.fontra/glyphs/A^1.json | head -1 | grep -o '[0-9.]*$')
b=$(grep -o '"xAdvance": [0-9.]*' wynik/a-pol.fontra/glyphs/A^1.json | head -1 | grep -o '[0-9.]*$')
awk -v a="$a" -v b="$b" 'BEGIN{printf "stosunek %.2f\n", b / a}'
# oczekiwane: stosunek 0.50
```

### Scalanie dwóch źródeł

```bash przepis
F="/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf"
$SKILL_DIR/scripts/podzbior-kroju.sh "$F" a.fontra A wynik > /dev/null
$SKILL_DIR/scripts/podzbior-kroju.sh "$F" b.fontra B wynik > /dev/null
fontra-workflow $SKILL_DIR/assets/scalanie.yaml --output-dir wynik --substitute "ZRODLO_1:$PWD/wynik/a.fontra" --substitute "ZRODLO_2:$PWD/wynik/b.fontra" --substitute CEL:ab.fontra > /dev/null 2>&1
ls wynik/ab.fontra/glyphs
# oczekiwane: A^1.json
# oczekiwane: B^1.json
```

Powtórzony glif w obu źródłach daje ostrzeżenie `Glyph 'B' exists in both fonts`, a w wyniku zostaje pierwszy.

### Zapis do TTF nie jest obsługiwany

```bash przepis
F="/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf"
$SKILL_DIR/scripts/podzbior-kroju.sh "$F" kroj.ttf A wynik 2>&1 | grep -o "zapis tylko do .fontra, .ufo albo .designspace" || true
# oczekiwane: zapis tylko do .fontra, .ufo albo .designspace
```

Skrypt odrzuca cel binarny od razu; sam program kończy się `ValueError: Creating a new .ttf file is not supported`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FileNotFoundError: …/assets/…` | ścieżka względna liczona od katalogu pliku YAML | ścieżki bezwzględne (`$PWD/…`) |
| `Folder not found` | `--output-dir` nie istnieje | `mkdir` przed uruchomieniem |
| `Creating a new .ttf file is not supported` | zapis tylko źródeł | `.fontra`, `.ufo`, `.designspace`, potem `fontc` |
| `The single-UFO backend does not support variation axes` | oś zmienności w zapisie UFO | `instantiate` albo zapis `.fontra` |
| oś nie znika po `instantiate` | zła nazwa osi w `location` | nazwa z `font-data.json` (`wght`) |
| TTF wczytany i zapisany traci hinting | tylko źródła przenoszą kontury | hinting po kompilacji `fontc` |
| podzbiór ma więcej glifów niż podano | zamiany złożone ciągną składowe | oczekiwane, np. `Aogonek` plus `uni0328` |

Filtry, podstawianie wartości, opcje: `references/filtry-i-przeplywy.md`. Formaty i droga do binarki: `references/formaty-i-ograniczenia.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/podzbior-kroju.sh` | podzbiór glifów dowolnego kroju do `.fontra`, `.ufo` albo `.designspace` z kontrolą wyniku |
| `assets/podzbior.yaml` | szablon podzbioru z kluczami `ZRODLO`, `GLIFY`, `CEL` |
| `assets/instancja.yaml` | szablon instancji kroju zmiennego (`WAGA`) |
| `assets/skalowanie.yaml` | szablon skalowania (`WSPOLCZYNNIK`) |
| `assets/scalanie.yaml` | szablon scalania dwóch źródeł |
| `references/filtry-i-przeplywy.md` | lista filtrów, struktura przepływu, `--substitute`, ścieżki, opcje |
| `references/formaty-i-ograniczenia.md` | formaty odczytu i zapisu, osie a UFO, układ `.fontra`, kolejność pracy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontra-workflow` · danaco-id-0560 · plik `SKILL.md`
