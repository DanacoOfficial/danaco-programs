---
name: vale
description: "vale 3.19 to linter prozy według reguł YAML dla Markdown, AsciiDoc, reStructuredText i HTML: terminologia marki (zamień X na Y), zakazane zwroty, polska typografia (półpauza, cudzysłowy „”, podwójne spacje), kolokwializmy, spójność zapisu, powtórzenia; pomija bloki kodu, wynik tekstowy albo JSON z kodem wyjścia dla kontroli publikacji. Używaj zawsze, gdy trzeba wymusić słownik terminów i typografię w dokumentacji albo tekstach marketingowych, sprawdzić prozę przed publikacją, wpiąć kontrolę tekstu w commit lub CI, albo sprawdzić angielski tekst stylem write-good i proselint. Pisownię polską sprawdza hunspell, gramatykę languagetool, typografię poprawia typograf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0468
  program: vale
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.19.0"
---

# vale

Vale nie zna języka — dopasowuje wzorce z reguł YAML, więc reguły własne działają tak samo na
polskim i angielskim tekście. Gotowe pakiety na dysku są wyłącznie angielskie; do polskiej prozy
użyj stylów z `assets/styles`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `vale` (plik wykonywalny Go) |
| wersja | vale version 3.19.0 |
| pakiety angielskie | `write-good`, `proselint` w `/danaco-nexus/danaco-programs/dokumenty/vale/program/styles` |
| style polskie w paczce | `assets/styles/TypografiaPL` (Pauza, Cudzyslow, Spacje, Kolokwializmy), `assets/styles/Marka` (Terminologia) |
| kody wyjścia | 0 brak alertów na poziomie `error`; 1 są błędy; 2 błąd konfiguracji (`E100`, `E201`) |
| czas | ok. 0,01 s na plik |

Kiedy co innego: pisownia polska — `hunspell`, `cspell`; gramatyka i interpunkcja — `languagetool`;
automatyczna poprawa typografii — `typograf`; literówki w kodzie — `typos`; styl kodu —
lintery języka.

## Konfiguracja i opcje

Bez `.vale.ini` (w katalogu bieżącym lub wyżej) albo `--config` program kończy się `E100 [.vale.ini
not found]` i kodem 2. Minimalny plik:

```ini
StylesPath = styles
MinAlertLevel = suggestion
[*.md]
BasedOnStyles = TypografiaPL, Marka
```

| Opcja | Działanie |
|---|---|
| `--config=PLIK` | inny plik konfiguracji (profil) |
| `--output=line` / `JSON` | wiersz na alert / JSON do `jq` |
| `--minAlertLevel=error` | tylko błędy — kontrola publikacji |
| `--glob='*.{md,mdx}'` | filtr plików przy katalogu |
| `--filter='.Name == "Marka.Terminologia"'` | tylko wybrana reguła |
| `--no-exit` | zawsze kod 0 (raport informacyjny) |

## Przepisy

### Polski tekst: typografia, kolokwializmy i terminologia

```bash przepis
cp -r $SKILL_DIR/assets/styles .
printf 'StylesPath = styles\nMinAlertLevel = suggestion\n[*.md]\nBasedOnStyles = TypografiaPL, Marka\n' > .vale.ini
F='```'
printf '# Oferta\n\nW każdym bądź razie  agent AI wymaga setup - prosto.\nIlość osób w zespole to "pięć".\n\n%s\necho "kod - nie sprawdzaj"\n%s\n' "$F" "$F" > t.md
vale --output=line t.md || echo kod=$?
# oczekiwane: t.md:3:1:TypografiaPL.Kolokwializmy:Napisz „w każdym razie” zamiast „W każdym bądź razie”.
# oczekiwane: TypografiaPL.Spacje:Podwójna spacja.
# oczekiwane: Marka.Terminologia:Użyj „agent” zamiast „agent AI”
# oczekiwane: TypografiaPL.Pauza:Użyj półpauzy
# oczekiwane: TypografiaPL.Cudzyslow:Polskie cudzysłowy
# oczekiwane: kod=1
```

Blok kodu Markdown jest pomijany (dywiz w `echo` nie dał alertu). Kod 1 wynika z reguł na poziomie
`error` (Spacje, Terminologia). Słownik terminów klienta wpisujesz w `styles/Marka/Terminologia.yml`.

### Kontrola publikacji i raport JSON

```bash przepis
cp -r $SKILL_DIR/assets/styles .
printf 'StylesPath = styles\n[*.md]\nBasedOnStyles = TypografiaPL, Marka\n' > .vale.ini
printf 'Tekst - z dywizem i "cudzysłowem".\n' > ostrzezenia.md
printf 'Agent AI  wymaga zmian.\n' > bledy.md
vale --minAlertLevel=error ostrzezenia.md > /dev/null && echo kontrola-przepuszcza
vale --minAlertLevel=error bledy.md > /dev/null || echo kontrola-blokuje
vale --output=JSON ostrzezenia.md bledy.md > raport.json || true; jq '[.[] | .[]] | length' raport.json
# oczekiwane: kontrola-przepuszcza
# oczekiwane: kontrola-blokuje
# oczekiwane: 4
```

O kodzie wyjścia decyduje `level` reguł, nie liczba alertów: 20 ostrzeżeń daje 0, jeden `error`
daje 1. W hooku commitów zostaw `--minAlertLevel=error`, resztę w raporcie redakcyjnym.

### Wyjątki w tekście i tekst angielski

```bash przepis
cp -r $SKILL_DIR/assets/styles .
printf 'StylesPath = styles\n[*.md]\nBasedOnStyles = TypografiaPL\n' > .vale.ini
printf '<!-- vale TypografiaPL.Pauza = NO -->\nCytat - zostawiamy.\n<!-- vale TypografiaPL.Pauza = YES -->\n\nTekst - tu alert.\n' > k.md
vale --output=line k.md || true
printf 'StylesPath = /danaco-nexus/danaco-programs/dokumenty/vale/program/styles\n[*.md]\nBasedOnStyles = write-good\n' > en.ini
printf 'This document was written by the team. It is very very good.\n' > en.md
vale --config=en.ini --output=line en.md | cut -d: -f4 | sort -u
# oczekiwane: k.md:5:6:TypografiaPL.Pauza
# oczekiwane: write-good.Passive
# oczekiwane: write-good.Weasel
```

Komentarz HTML wyłącza regułę tylko dla fragmentu (cytaty, nazwy własne, przykłady błędów) i jest
niewidoczny po renderowaniu. `write-good` i `proselint` uruchamiaj tylko na tekstach angielskich.

### Brak konfiguracji

```bash przepis
printf 'Tekst.\n' > a.md
vale a.md 2>&1 | grep -o 'E100 \[.vale.ini not found\]' || true
vale a.md > /dev/null 2>&1 || echo kod=$?
# oczekiwane: E100 [.vale.ini not found]
# oczekiwane: kod=2
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „0 alertów” na polskim tekście | pakiety `write-good`, `proselint` są angielskie | style z `assets/styles` albo własne |
| reguła nie łapie wyrazu na początku zdania | brak `ignorecase: true` | dodaj w regule |
| `E201 Invalid value` przy `StylesPath` | kilka katalogów z dwukropkiem w jednym wierszu | powtórz klucz `StylesPath` |
| komunikat „Napisz X zamiast Y” odwrócony | w `substitution` pierwszy `%s` to zamiennik | „Napisz „%s” zamiast „%s”.” |
| reguła na spacje i znaki nie działa | dopasowanie całych słów | `nonword: true` |
| literówki przechodzą | Vale nie sprawdza pisowni polskiej | `hunspell -d pl_PL -l` |

## Pliki paczki

- `assets/styles/TypografiaPL/Pauza.yml` — dywiz ze spacjami zamiast półpauzy; kopiuj z całym katalogiem do `styles/` projektu.
- `assets/styles/TypografiaPL/Cudzyslow.yml` — proste cudzysłowy zamiast „”; kopiuj jak wyżej.
- `assets/styles/TypografiaPL/Spacje.yml` — podwójne spacje (poziom `error`, blokuje kontrolę); kopiuj jak wyżej.
- `assets/styles/TypografiaPL/Kolokwializmy.yml` — kolokwializmy z gotowym zamiennikiem; rozszerzaj o zwroty klienta.
- `assets/styles/Marka/Terminologia.yml` — wzór słownika terminów marki (`substitution`); uzupełnij terminami klienta.
- `references/pakiety-i-reguly.md` — sięgnij przy tekstach angielskich, pisaniu własnych reguł (typy, pola) i łączeniu katalogów stylów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vale` · danaco-id-0468 · plik `SKILL.md`
